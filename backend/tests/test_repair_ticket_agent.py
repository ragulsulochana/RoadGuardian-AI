from uuid import uuid4
from fastapi.testclient import TestClient
from backend.app.main import app
from ai_services_ticket import EngineeringRepairTicketAIAgent, AutoGenerateTicketInput

client = TestClient(app)


def test_auto_generate_ticket_direct():
    agent = EngineeringRepairTicketAIAgent()
    input_data = AutoGenerateTicketInput(
        hazard_case_id="HZ-TEST-99",
        hazard_type="Deep Pothole",
        hazard_size_sq_m=2.5,
        location_address="Mount Road Signal, Ward 4",
        severity="HIGH",
        priority_score=85.0,
    )
    result = agent.auto_generate_ticket(input_data)
    assert result.ticket_number.startswith("WO-")
    assert result.priority == "CRITICAL"
    assert "Roads & Bridges" in result.department
    assert len(result.required_materials) >= 4
    assert len(result.repair_instructions) >= 5
    assert len(result.engineer_notes) > 0


def test_ticket_auto_generate_api():
    payload = {
        "hazard_case_id": "HZ-90412",
        "hazard_type": "Missing Manhole Cover",
        "hazard_size_sq_m": 0.8,
        "location_address": "School Zone Gate 2, Ward 2",
        "severity": "CRITICAL",
        "priority_score": 96.0,
    }
    response = client.post("/api/v1/tickets/auto-generate", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "ticket_number" in data
    assert "required_materials" in data
    assert "repair_instructions" in data
    assert "deadline" in data
    assert "department" in data


def test_ticket_pdf_download_api():
    ticket_id = uuid4()
    response = client.get(f"/api/v1/tickets/{ticket_id}/pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert b"%PDF-1.4" in response.content
