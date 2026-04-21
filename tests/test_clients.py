"""Tests for Client API endpoints. Run: pytest tests/ -v"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_client():
    payload = {
        "name": "Acme Corp",
        "email": "billing@acme.com",
        "external_id": "test_cus_001",
        "currency": "USD",
    }
    response = client.post("/clients/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Acme Corp"
    assert data["external_id"] == "test_cus_001"
    assert "id" in data


def test_create_duplicate_returns_409():
    payload = {"name": "Dupe Corp", "external_id": "test_cus_001"}
    response = client.post("/clients/", json=payload)
    assert response.status_code == 409


def test_list_clients():
    response = client.get("/clients/?page=1&size=10")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_client_not_found():
    response = client.get("/clients/99999")
    assert response.status_code == 404
