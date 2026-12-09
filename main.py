
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fee_calculator import calculate_fee
# Wiremit API - Decimal conversion fix

app = FastAPI(title="Wiremit Transfer Service")

# Temporary storage for API testing
transfers = {}
next_transfer_id = 1


class TransferRequest(BaseModel):
    amount: float = Field(gt=0, le=1000)


# Welcome endpoint
@app.get("/")
def read_root():
    return {
        "message": "Welcome to Wiremit Transfer Service"
    }


# Calculate transfer fee
@app.post("/calculate-fee")
def get_fee(request: TransferRequest):
    amount = float(request.amount)
    fee = float(calculate_fee(amount))
    total = round(amount + fee, 2)

    return {
        "amount": amount,
        "fee": round(fee, 2),
        "total": total
    }


# Create a new transfer
@app.post("/transfers")
def create_transfer(request: TransferRequest):
    global next_transfer_id

    amount = float(request.amount)
    fee = float(calculate_fee(amount))
    total = round(amount + fee, 2)

    transfer = {
        "id": next_transfer_id,
        "amount": amount,
        "fee": round(fee, 2),
        "total": total,
        "status": "pending"
    }

    transfers[next_transfer_id] = transfer
    next_transfer_id += 1

    return transfer


# Retrieve transfer details
@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    if transfer_id not in transfers:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found"
        )

    return transfers[transfer_id]


# Cancel a transfer
@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    if transfer_id not in transfers:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found"
        )

    if transfers[transfer_id]["status"] == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Transfer is already cancelled"
        )

    transfers[transfer_id]["status"] = "cancelled"

    return transfers[transfer_id]
