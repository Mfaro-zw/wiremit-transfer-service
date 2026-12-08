from fastapi import FastAPI
from pydantic import BaseModel
from fee_calculator import calculate_fee


app = FastAPI(title="Wiremit Transfer Service")


class TransferRequest(BaseModel):
    amount: float


@app.get("/")
def read_root():
    return {"message": "Welcome to Wiremit Transfer Service"}


@app.post("/calculate-fee")
def get_fee(request: TransferRequest):
    fee = calculate_fee(request.amount)
    total = request.amount + fee
    return {
        "amount": request.amount,
        "fee": round(fee, 2),
        "total": round(total, 2)
    }
