import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_full_system_integration_lifecycle():
    # 1. Citizen Report Creation
    report_payload = {
        "title": "Severe Pothole on Anna Salai Main Road",
        "description": "Deep crater pothole causing heavy traffic slowdown and accident risk near school gate.",
        "hazard_type_id": "00000000-0000-0000-0000-000000000001",
        "latitude": 13.0827,
        "longitude": 80.2707,
        "address_text": "Anna Salai, Ward 4, Chennai",
    }
    report_res = client.post("/api/v1/reports", json=report_payload)
    assert report_res.status_code == 201
    report_data = report_res.json()
    tracking_code = report_data["tracking_code"]
    assert tracking_code.startswith("RG-")

    # 2. Public Tracking Verification
    track_res = client.get(f"/api/v1/reports/track/{tracking_code}")
    assert track_res.status_code == 200
    assert track_res.json()["tracking_code"] == tracking_code

    # 3. AI Priority Score Calculation
    priority_payload = {
        "hazard_case_id": report_data["id"],
        "hazard_type": "Pothole",
        "hazard_size_sq_m": 2.8,
        "road_category": "Arterial Road",
        "traffic_density": "High",
        "school_distance_meters": 80.0,
    }
    prio_res = client.post("/api/v1/priorities/calculate", json=priority_payload)
    assert prio_res.status_code == 200
    prio_data = prio_res.json()
    assert prio_data["priority_score"] >= 75.0

    # 4. AI Cost Quotation Generation
    cost_payload = {
        "hazard_case_id": "00000000-0000-0000-0000-000000000001",
        "hazard_type": "Pothole",
        "hazard_size_sq_m": 2.8,
        "depth_meters": 0.12,
        "urgency_level": "HIGH",
    }
    cost_res = client.post("/api/v1/costs/quotation", json=cost_payload)
    assert cost_res.status_code == 200
    cost_data = cost_res.json()
    assert cost_data["total_estimated_cost"] > 0

    # 5. Engineering Work Order Auto-Generation
    ticket_payload = {
        "hazard_case_id": report_data["id"],
        "hazard_type": "Deep Pothole",
        "hazard_size_sq_m": 2.8,
        "location_address": "Anna Salai, Ward 4, Chennai",
        "severity": "HIGH",
        "priority_score": prio_data["priority_score"],
    }
    ticket_res = client.post("/api/v1/tickets/auto-generate", json=ticket_payload)
    assert ticket_res.status_code == 201
    ticket_data = ticket_res.json()
    assert ticket_data["ticket_number"].startswith("WO-")

    # 6. Logistics Dispatch Optimization
    dispatch_payload = {
        "ticket_id": ticket_data["ticket_number"],
        "hazard_type": "Deep Pothole",
        "location_address": "Anna Salai, Ward 4, Chennai",
        "priority_score": prio_data["priority_score"],
        "severity": "HIGH",
    }
    dispatch_res = client.post("/api/v1/dispatch/recommendations", json=dispatch_payload)
    assert dispatch_res.status_code == 200
    dispatch_data = dispatch_res.json()
    assert "assigned_engineer_name" in dispatch_data

    # 7. Omnichannel Notification Delivery
    notif_payload = {
        "recipient_type": "CITIZEN",
        "recipient_contact": "citizen@example.com",
        "event_type": "COMPLAINT_UPDATE",
        "tracking_code": tracking_code,
        "hazard_title": report_data["title"],
        "current_status": "WORK_ORDER_ASSIGNED",
    }
    notif_res = client.post("/api/v1/notifications/dispatch", json=notif_payload)
    assert notif_res.status_code == 201
    assert len(notif_res.json()["dispatched_channels"]) == 5
