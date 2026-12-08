from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Wiremit Transfer Service"}

def test_calculate_fee_normal():
    response = client.post("/calculate-fee", json={"amount": 100.0})
    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 100.0
    assert data["fee"] == 3.0
    assert data["total"] == 103.0

def test_calculate_fee_minimum():
    response = client.post("/calculate-fee", json={"amount": 50.0})
    assert response.status_code == 200
    data = response.json()
    assert data["fee"] == 2.0
    assert data["total"] == 52.0
