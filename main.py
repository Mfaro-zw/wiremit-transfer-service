
import os
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from fee_calculator import calculate_fee

app = FastAPI(title="Wiremit Transfer Service")


# Connect to Neon PostgreSQL
def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg.connect(database_url, row_factory=dict_row)


# Transfer request model
class TransferRequest(BaseModel):
    customer_id: int = Field(gt=0)
    recipient_id: int = Field(gt=0)
    amount: Decimal = Field(ge=10, le=1000)


# Format database transfer records
def format_transfer(transfer):
    transfer["amount"] = float(transfer["amount"])
    transfer["fee"] = float(transfer["fee"])
    transfer["total"] = float(transfer["total"])
    return transfer


# Welcome endpoint
@app.get("/")
def read_root():
    return {
        "message": "Welcome to Wiremit Transfer Service"
    }


# Calculate transfer fee
@app.post("/calculate-fee")
def get_fee(request: TransferRequest):
    amount = request.amount
    fee = Decimal(str(calculate_fee(float(amount)))).quantize(
        Decimal("0.01")
    )
    total = amount + fee

    return {
        "amount": float(amount),
        "fee": float(fee),
        "total": float(total)
    }


# Create a new transfer in PostgreSQL
@app.post("/transfers")
def create_transfer(request: TransferRequest):
    amount = request.amount
    fee = Decimal(str(calculate_fee(float(amount)))).quantize(
        Decimal("0.01")
    )
    total = amount + fee

    try:
        with get_connection() as conn:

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
                    status_code=404,
                    detail="Recipient not found for this customer"
                )

            transfer = conn.execute(
                """
                INSERT INTO transfers (
                    customer_id,
                    recipient_id,
                    amount,
                    fee,
                    total,
                    status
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

    except HTTPException:
        raise


# Retrieve transfer details from PostgreSQL
@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    with get_connection() as conn:
        transfer = conn.execute(
            """
            SELECT *
            FROM transfers
            WHERE id = %s
            """,
            (transfer_id,)
        ).fetchone()

        if transfer is None:
            raise HTTPException(
                status_code=404,
                detail="Transfer not found"
            )

        return format_transfer(transfer)


# Cancel a transfer in PostgreSQL
@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    with get_connection() as conn:
        transfer = conn.execute(
            """
            SELECT *
            FROM transfers
            WHERE id = %s
            """,
            (transfer_id,)
        ).fetchone()

        if transfer is None:
            raise HTTPException(
                status_code=404,
                detail="Transfer not found"
            )

        if transfer["status"] == "CANCELLED":
            raise HTTPException(
                status_code=400,
                detail="Transfer is already cancelled"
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
