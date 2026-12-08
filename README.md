# Wiremit Transfer Service

A FastAPI microservice for calculating transfer fees.

## Fee Rules
- Fee = 3% of transfer amount
- Minimum fee = $2.00

## Project Structure
- `schema.sql` — Database schema
- `seed.sql` — Sample data
- `queries.sql` — Example queries
- `fee_calculator.py` — Core fee logic
- `main.py` — FastAPI API endpoints
- `requirements.txt` — Dependencies
- `test_api.py` — Automated tests

## Run Locally
```bash
pip install -r requirements.txt
uvicorn main:app --reload
