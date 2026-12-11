
import os

import psycopg
import pytest
from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


@pytest.fixture
def database_pair():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        pytest.skip("DATABASE_URL is not configured")

    with psycopg.connect(database_url) as conn:
        row = conn.execute(
            """
            SELECT customer_id, id
            FROM recipients
            ORDER BY id
            LIMIT 1
            """
        ).fetchone()

    if row is None:
        pytest.fail("No test recipient found in the database")

    return row[0], row[1]


@pytest.fixture
def created_transfer(database_pair):
    customer_id, recipient_id = database_pair

    response = client.post(
        "/transfers",
        json={
            "customerId": customer_id,
            "recipientId": recipient_id,
            "amount": 100
        }
    )

    assert response.status_code == 201

    transfer = response.json()

    yield transfer

    database_url = os.getenv("DATABASE_URL")

    with psycopg.connect(database_url) as conn:
        conn.execute(
            "DELETE FROM transfers WHERE id = %s",
            (transfer["id"],)
        )


def test_welcome_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


def test_health_endpoint():
    if not os.getenv("DATABASE_URL"):
        pytest.skip("DATABASE_URL is not configured")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_calculate_fee():
    response = client.post(
        "/calculate-fee",
        json={"amount": 100}
    )

    assert response.status_code == 200
    assert response.json()["fee"] == 3
    assert response.json()["total"] == 103


def test_calculate_fee_minimum():
    response = client.post(
        "/calculate-fee",
        json={"amount": 10}
    )

    assert response.status_code == 200
    assert response.json()["fee"] == 2
    assert response.json()["total"] == 12


def test_create_transfer(created_transfer):
    assert created_transfer["amount"] == 100
    assert created_transfer["fee"] == 3
    assert created_transfer["total"] == 103
    assert created_transfer["status"] == "PENDING"


def test_retrieve_transfer(created_transfer):
    response = client.get(
        f"/transfers/{created_transfer['id']}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == created_transfer["id"]


def test_cancel_transfer(created_transfer):
    response = client.patch(
        f"/transfers/{created_transfer['id']}/cancel"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_cancel_non_pending_transfer(created_transfer):
    transfer_id = created_transfer["id"]

    first_response = client.patch(
        f"/transfers/{transfer_id}/cancel"
    )

    assert first_response.status_code == 200

    second_response = client.patch(
        f"/transfers/{transfer_id}/cancel"
    )

    assert second_response.status_code == 409


def test_retrieve_missing_transfer(database_pair):
    response = client.get("/transfers/9223372036854775807")

    assert response.status_code == 404


def test_cancel_missing_transfer(database_pair):
    response = client.patch(
        "/transfers/9223372036854775807/cancel"
    )

    assert response.status_code == 404


def test_invalid_transfer_amount(database_pair):
    customer_id, recipient_id = database_pair

    response = client.post(
        "/transfers",
        json={
            "customerId": customer_id,
            "recipientId": recipient_id,
            "amount": 1001
        }
    )

    assert response.status_code == 400


def test_customer_transfers(database_pair):
    customer_id, recipient_id = database_pair

    response = client.get(
        f"/customers/{customer_id}/transfers"
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_customer_transfers_with_status(database_pair):
    customer_id, recipient_id = database_pair

    response = client.get(
        f"/customers/{customer_id}/transfers?status=PENDING"
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_invalid_customer_transfer_status(database_pair):
    customer_id, recipient_id = database_pair

    response = client.get(
        f"/customers/{customer_id}/transfers?status=INVALID"
    )

    assert response.status_code == 400
