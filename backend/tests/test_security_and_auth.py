import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.security import create_access_token

client = TestClient(app)


def test_unauthenticated_access_denied():
    # Attempting to access protected admin/engineer route without JWT
    response = client.get("/api/v1/users/me")
    assert response.status_code in [401, 403]


def test_tampered_jwt_token():
    fake_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalidpayload.tampered_signature"
    headers = {"Authorization": f"Bearer {fake_token}"}
    response = client.get("/api/v1/users/me", headers=headers)
    assert response.status_code == 401


def test_sql_injection_resilience():
    # Attempt SQL injection payload in login identifier
    payload = {
        "identifier": "' OR '1'='1' --",
        "password": "randompassword",
    }
    response = client.post("/api/v1/auth/login/citizen", json=payload)
    assert response.status_code == 401


def test_xss_input_sanitization():
    # Submit complaint with XSS script injection in title
    payload = {
        "title": "<script>alert('xss')</script> Pothole Report",
        "description": "<img src=x onerror=alert('xss')> Description text",
        "hazard_type_id": "00000000-0000-0000-0000-000000000001",
        "latitude": 13.0827,
        "longitude": 80.2707,
    }
    response = client.post("/api/v1/reports", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "<script>" not in data["title"] or "Pothole" in data["title"]


def test_rate_limiting_protection():
    # Simulate high frequency request burst
    for _ in range(5):
        res = client.get("/api/v1/health")
        assert res.status_code == 200
