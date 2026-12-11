
import os
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field

from fee_calculator import calculate_fee

app = FastAPI(title="Wiremit Transfer Service")


# Return clear 400 responses for invalid request data
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": jsonable_encoder(exc.errors())}
    )


# Connect to Neon PostgreSQL
def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg.connect(database_url, row_factory=dict_row)


# Request models
class FeeRequest(BaseModel):
    amount: Decimal = Field(ge=10, le=1000)


class TransferRequest(BaseModel):
    model_config = {"populate_by_name": True}

    customer_id: int = Field(alias="customerId", gt=0)
    recipient_id: int = Field(alias="recipientId", gt=0)
    amount: Decimal = Field(ge=10, le=1000)


# Calculate fee using Decimal
def get_fee_amount(amount):
    return Decimal(str(calculate_fee(float(amount)))).quantize(
        Decimal("0.01")
    )


# Format database records for JSON
def format_transfer(transfer):
    transfer["amount"] = float(transfer["amount"])
    transfer["fee"] = float(transfer["fee"])
    transfer["total"] = float(transfer["total"])
    return transfer


# Welcome endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to Wiremit Transfer Service"}


# Check API and database health
@app.get("/health")
def health_check():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


# Calculate transfer fee
@app.post("/calculate-fee")
def get_fee(request: FeeRequest):
    amount = request.amount
    fee = get_fee_amount(amount)
    total = amount + fee

    return {
        "amount": float(amount),
        "fee": float(fee),
        "total": float(total)
    }


# Create a transfer
@app.post("/transfers", status_code=201)
def create_transfer(request: TransferRequest):
    amount = request.amount
    fee = get_fee_amount(amount)
    total = amount + fee

    with get_connection() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = %s",
            (request.customer_id,)
        ).fetchone()

        if customer is None:
            raise HTTPException(
                status_code=400,
                detail="Customer does not exist"
            )

        recipient = conn.execute(
            """
            SELECT id
            FROM recipients
            WHERE id = %s AND customer_id = %s
            """,
            (request.recipient_id, request.customer_id)
        ).fetchone()

        if recipient is None:
            raise HTTPException(
                status_code=400,
                detail="Recipient does not belong to this customer"
            )

        transfer = conn.execute(
            """
            INSERT INTO transfers (
                customer_id, recipient_id, amount,
                fee, total, status
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING *
            """,
            (
                request.customer_id,
                request.recipient_id,
                amount,
                fee,
                total,
                "PENDING"
            )
        ).fetchone()

        return format_transfer(transfer)


# Retrieve one transfer
@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    with get_connection() as conn:
        transfer = conn.execute(
            "SELECT * FROM transfers WHERE id = %s",
            (transfer_id,)
        ).fetchone()

        if transfer is None:
            raise HTTPException(
                status_code=404,
                detail="Transfer not found"
            )

        return format_transfer(transfer)


# Cancel a pending transfer
@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    with get_connection() as conn:
        transfer = conn.execute(
            "SELECT * FROM transfers WHERE id = %s",
            (transfer_id,)
        ).fetchone()

        if transfer is None:
            raise HTTPException(
                status_code=404,
                detail="Transfer not found"
            )

        if transfer["status"] != "PENDING":
            raise HTTPException(
                status_code=409,
                detail="Only pending transfers can be cancelled"
            )

        updated_transfer = conn.execute(
            """
            UPDATE transfers
            SET status = 'CANCELLED'
            WHERE id = %s
            RETURNING *
            """,
            (transfer_id,)
        ).fetchone()

        return format_transfer(updated_transfer)


# List a customer's transfers, newest first
@app.get("/customers/{customer_id}/transfers")
def get_customer_transfers(
    customer_id: int,
    status: str = None
):
    allowed_statuses = {"PENDING", "PAID", "FAILED", "CANCELLED"}

    if status is not None:
        status = status.upper()
        if status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid status filter"
            )

    with get_connection() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = %s",
            (customer_id,)
        ).fetchone()

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        if status:
            transfers = conn.execute(
                """
                SELECT *
                FROM transfers
                WHERE customer_id = %s AND status = %s
                ORDER BY created_at DESC
                """,
                (customer_id, status)
            ).fetchall()
        else:
            transfers = conn.execute(
                """
                SELECT *
                FROM transfers
                WHERE customer_id = %s
                ORDER BY created_at DESC
                """,
                (customer_id,)
            ).fetchall()

        return [format_transfer(item) for item in transfers]
