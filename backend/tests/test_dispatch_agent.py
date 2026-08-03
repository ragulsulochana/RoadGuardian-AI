from fastapi.testclient import TestClient
from backend.app.main import app
from ai_services_dispatch import DispatchAIAgent, DispatchAgentInput

client = TestClient(app)


def test_dispatch_agent_direct_optimization():
    agent = DispatchAIAgent()
    input_data = DispatchAgentInput(
        ticket_id="WO-849201",
        hazard_type="Deep Pothole",
        location_address="Mount Road Signal, Ward 4",
        priority_score=88.0,
        severity="HIGH",
    )
    result = agent.optimize_dispatch(input_data)

    assert result.dispatch_id.startswith("DSP-")
    assert result.assigned_engineer_name is not None
    assert result.assigned_vehicle_code is not None
    assert result.assigned_repair_team is not None
    assert result.route_travel_time_minutes > 0
    assert len(result.notification_payloads) == 3


def test_dispatch_recommendation_api():
    payload = {
        "ticket_id": "WO-849202",
        "hazard_type": "Missing Manhole Cover",
        "location_address": "School Zone Gate 2, Ward 2",
        "priority_score": 96.0,
        "severity": "CRITICAL",
    }
    response = client.post("/api/v1/dispatch/recommendations", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "assigned_engineer_name" in data
    assert "assigned_vehicle_code" in data
    assert "assigned_repair_team" in data
    assert "sla_deadline" in data
    assert len(data["notification_payloads"]) == 3


def test_dispatch_priority_queue_ranking():
    agent = DispatchAIAgent()
    tickets = [
        {"id": "WO-1", "priority_score": 45.0},
        {"id": "WO-2", "priority_score": 95.0},
        {"id": "WO-3", "priority_score": 72.0},
    ]
    ranked = agent.rank_priority_queue(tickets)
    assert ranked[0]["id"] == "WO-2"
    assert ranked[1]["id"] == "WO-3"
    assert ranked[2]["id"] == "WO-1"
