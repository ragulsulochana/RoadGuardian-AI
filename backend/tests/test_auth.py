import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_citizen_registration_validation():
    # Test weak password validation
    payload = {
        "organization_code": "city-ops",
        "first_name": "Test",
        "last_name": "Citizen",
        "email": "invalid_email",
        "password": "123",
    }
    response = client.post("/api/v1/auth/register/citizen", json=payload)
    assert response.status_code == 422


def test_otp_dispatch_endpoint():
    payload = {"phone_or_email": "+919876543210"}
    response = client.post("/api/v1/auth/otp/send", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "OTP successfully dispatched" in data["message"]
    assert "otp_code_dev_only" in data


def test_forgot_password_endpoint():
    payload = {"email": "citizen.test@example.com"}
    response = client.post("/api/v1/auth/password/forgot", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
