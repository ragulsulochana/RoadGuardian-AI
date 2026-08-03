from fastapi.testclient import TestClient
from backend.app.main import app
from ai_services_cost import CostEstimationAIAgent, CostEstimationInput

client = TestClient(app)


def test_pothole_cost_breakdown():
    agent = CostEstimationAIAgent()
    input_data = CostEstimationInput(
        hazard_type="Deep Pothole",
        hazard_size_sq_m=2.5,
        depth_meters=0.12,
        urgency_level="HIGH",
    )
    quotation = agent.generate_quotation(input_data)
    assert quotation.estimated_repair_time_hours > 0
    categories = [item.item_category for item in quotation.line_items]
    assert "Asphalt" in categories
    assert "Concrete" in categories
    assert "Labor" in categories
    assert "Transport" in categories
    assert "Machinery" in categories
    assert "Fuel" in categories
    assert quotation.total_estimated_cost > quotation.subtotal_cost


def test_manhole_cost_breakdown():
    agent = CostEstimationAIAgent()
    input_data = CostEstimationInput(
        hazard_type="Missing Manhole",
        hazard_size_sq_m=0.8,
        depth_meters=0.5,
        urgency_level="EMERGENCY",
    )
    quotation = agent.generate_quotation(input_data)
    categories = [item.item_category for item in quotation.line_items]
    assert "Steel" in categories
    assert "Concrete" in categories


def test_cost_quotation_api():
    payload = {
        "hazard_case_id": "00000000-0000-0000-0000-000000000001",
        "hazard_type": "Pothole",
        "hazard_size_sq_m": 3.0,
        "depth_meters": 0.1,
        "urgency_level": "HIGH",
    }
    response = client.post("/api/v1/costs/quotation", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "quotation_id" in data
    assert "line_items" in data
    assert len(data["line_items"]) >= 5
    assert data["total_estimated_cost"] > 0
