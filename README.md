Wiremit Transfer Service

A Python FastAPI microservice for calculating international money transfer fees and managing transfer requests.

Fee Rules

- Transfer fee: 3% of the transfer amount.
- Minimum fee: $2.00.
- Supported transfer amounts: $10–$1,000.
- Fees are rounded to two decimal places.

API Endpoints

Method| Endpoint| Description
GET| "/"| Welcome message
POST| "/calculate-fee"| Calculate transfer fees
POST| "/transfers"| Create a transfer
GET| "/transfers/{transfer_id}"| Retrieve transfer details
PATCH| "/transfers/{transfer_id}/cancel"| Cancel a transfer

Project Structure

- "main.py" — FastAPI application and endpoints.
- "fee_calculator.py" — Transfer fee calculation logic.
- "schema.sql" — PostgreSQL database schema.
- "seed.sql" — Sample database records.
- "queries.sql" — SQL queries for customer and transfer data.
- "test_api.py" — Automated API tests.
- "requirements.txt" — Python dependencies.
- ".github/workflows/tests.yml" — GitHub Actions automated testing workflow.

Technologies Used

- Python
- FastAPI
- Pydantic
- PostgreSQL
- SQL
- Pytest
- GitHub Actions

Installation and Setup

Clone the repository:

git clone https://github.com/Mfaro-zw/wiremit-transfer-service.git

Navigate into the project directory:

cd wiremit-transfer-service

Install dependencies:

pip install -r requirements.txt

Run Locally

Start the FastAPI application:

uvicorn main:app --reload

Open the API documentation in your browser:

http://127.0.0.1:8000/docs

Running Tests

Execute automated tests using:

pytest -v

GitHub Actions is configured to run automated tests when changes are pushed to the main branch or pull requests are opened.

Current Implementation

The API currently supports fee calculation, transfer creation, transfer retrieval, and transfer cancellation.

Transfer records currently use temporary in-memory storage. PostgreSQL database integration is a subsequent development step.

Repository

GitHub: https://github.com/Mfaro-zw/wiremit-transfer-service

## Docker Setup

Build the Docker image:

```bash
docker build -t wiremit-transfer-service .
```

Run the application:

```bash
docker run -p 8000:8000 \
  -e DATABASE_URL="your_database_connection_string" \
  wiremit-transfer-service
```

Replace `your_database_connection_string` with your Neon PostgreSQL connection string.

Access the API:

- API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Deployment

The application is deployed on Render:

https://wiremit-transfer-service.onrender.com

Interactive API documentation:

https://wiremit-transfer-service.onrender.com/docs
