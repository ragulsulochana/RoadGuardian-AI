from fastapi.testclient import TestClient
from backend.app.main import app
from ai_services_notification import NotificationAIAgent, NotificationAgentInput

client = TestClient(app)


def test_notification_agent_omnichannel():
    agent = NotificationAIAgent()
    input_data = NotificationAgentInput(
        recipient_type="CITIZEN",
        recipient_contact="citizen@example.com",
        event_type="COMPLAINT_SUBMITTED",
        tracking_code="RG-CHEN-849201",
        hazard_title="Deep Pothole near Bus Stop",
    )
    result = agent.dispatch_omnichannel(input_data)
    assert result.notification_id.startswith("NTF-")
    assert len(result.dispatched_channels) == 5
    channel_names = [ch.channel for ch in result.dispatched_channels]
    assert "EMAIL" in channel_names
    assert "SMS" in channel_names
    assert "WHATSAPP" in channel_names
    assert "PUSH" in channel_names
    assert "IN_APP" in channel_names


def test_notification_dispatch_api():
    payload = {
        "recipient_type": "CITIZEN",
        "recipient_contact": "citizen@example.com",
        "event_type": "REPAIR_COMPLETED",
        "tracking_code": "RG-CHEN-849201",
        "hazard_title": "Deep Pothole near Bus Stop",
        "current_status": "CLOSED",
        "assigned_crew": "Zone 4 Asphalt Repair Crew",
    }
    response = client.post("/api/v1/notifications/dispatch", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "notification_id" in data
    assert len(data["dispatched_channels"]) == 5
