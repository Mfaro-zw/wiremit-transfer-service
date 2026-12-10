
# Wiremit Transfer Service

A simple REST API for managing money transfers in USD. Built as part of the Wiremit Graduate Trainee Engineering practical assessment.

## 1. Project Overview

The service allows customers to create and manage transfers to their registered recipients.

### Transfer Rules

- All transfers are in USD.
- Minimum transfer amount: $10.
- Maximum transfer amount: $1,000.
- Transfer fee: 3% of the transfer amount.
- Minimum transfer fee: $2.
- New transfers are created with a PENDING status.
- Only PENDING transfers can be cancelled.

### Fee Calculation

The fee is calculated as:

`Fee = Maximum of (3% of amount, $2)`

Examples:

| Amount | Fee | Total |
|---:|---:|---:|
| $10.00 | $2.00 | $12.00 |
| $50.00 | $2.00 | $52.00 |
| $66.67 | $2.00 | $68.67 |
| $100.00 | $3.00 | $103.00 |
| $1,000.00 | $30.00 | $1,030.00 |

## 2. Technologies Used

- Python 3.11
- FastAPI
- PostgreSQL
- Neon PostgreSQL
- Psycopg
- Pytest
- Docker
- Docker Compose
- GitHub Actions
- Render

## 3. Project Structure

```text
wiremit-transfer-service/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── requirements.txt
├── schema.sql
├── seed.sql
├── queries.sql
├── fee_calculator.py
├── test_fee_calculator.py
├── test_api.py
├── main.py
└── README.md
```

## 4. Running the Project with Docker

### Requirements

- Docker
- Docker Compose

### Setup

1. Clone the repository:

```bash
git clone https://github.com/Mfaro-zw/wiremit-transfer-service.git
cd wiremit-transfer-service
```

2. Copy `.env.example` to `.env`.

3. Update the environment variables if necessary. Ensure the database password in `DATABASE_URL` matches `POSTGRES_PASSWORD`.

4. Build and start the API and PostgreSQL database:

```bash
docker compose up --build
```

The database is initialised using `schema.sql` and populated with sample data from `seed.sql`.

The API will be available at:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

Health check:

`http://localhost:8000/health`

To stop the services:

```bash
docker compose down
```

## 5. Running the Project Without Docker

Install the dependencies:

```bash
pip install -r requirements.txt
```

Configure the `DATABASE_URL` environment variable with a valid PostgreSQL connection string.

Start the API:

```bash
uvicorn main:app --reload
```

## 6. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Check API and database health |
| POST | `/calculate-fee` | Calculate transfer fee |
| POST | `/transfers` | Create a transfer |
| GET | `/transfers/{transfer_id}` | Retrieve a transfer |
| PATCH | `/transfers/{transfer_id}/cancel` | Cancel a pending transfer |
| GET | `/customers/{customer_id}/transfers` | List customer transfers |

The customer transfers endpoint supports an optional status filter, for example:

`/customers/1/transfers?status=PENDING`

### Example: Create a Transfer

Request:

```json
{
  "customerId": 1,
  "recipientId": 1,
  "amount": 100
}
```

A successful request returns HTTP 201 and stores the transfer with its calculated fee, total, and PENDING status.

Invalid amounts and invalid customer or recipient combinations return clear error responses.

## 7. Database

The PostgreSQL database contains three main tables:

- `customers` - stores customer information.
- `recipients` - stores recipients belonging to customers.
- `transfers` - stores transfer amounts, fees, totals, statuses, and timestamps.

The database schema includes primary keys, foreign keys, and constraints to protect data integrity.

`seed.sql` provides sample records.

`queries.sql` contains reporting queries, including pending transfers older than one hour, monthly customer transfer totals and fees, and customers who have never sent a transfer.

## 8. Running Tests

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the automated tests:

```bash
pytest -v
```

The fee calculator tests cover all five required fee examples.

API tests cover transfer creation, retrieval, cancellation, validation, and customer transfer listing. Database-dependent API tests require a configured `DATABASE_URL`.

## 9. Continuous Integration

GitHub Actions automatically runs the test suite when changes are pushed to the main branch or a pull request is opened.

The workflow is configured in:

`.github/workflows/tests.yml`

## 10. Assumptions and Design Decisions

- PostgreSQL was selected for relational data storage and transaction support.
- A recipient must belong to the customer initiating the transfer.
- Transfer amounts are restricted to the range of $10 to $1,000.
- The minimum fee is $2, even when 3% of the transfer amount is lower.
- New transfers start with PENDING status.
- Only pending transfers can be cancelled.
- Environment variables are used for database configuration rather than hardcoding credentials.
- Decimal arithmetic is used when calculating and storing monetary values.

## 11. Future Improvements

- Add customer authentication and authorisation.
- Add pagination to transfer listing.
- Introduce structured application logging.
- Add more comprehensive integration tests.
- Add transfer processing and payment-provider integration.

## 12. Deployment

The API is deployed on Render and uses a Neon PostgreSQL database.

Live API:

https://wiremit-transfer-service.onrender.com

Interactive API documentation:

https://wiremit-transfer-service.onrender.com/docs

Health check:

https://wiremit-transfer-service.onrender.com/health
