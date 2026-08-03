from fastapi.testclient import TestClient

from backend.app.main import app
from ai_services_severity import SeverityAIAgent, SeverityAgentInput

client = TestClient(app)


def test_severity_agent_critical_calculation():
    agent = SeverityAIAgent()
    input_data = SeverityAgentInput(
        hazard_type="Deep Pothole",
        hazard_size_sq_m=2.8,
        road_category="Highway",
        traffic_density="Extreme",
        school_distance_meters=80.0,
        hospital_distance_meters=150.0,
        accident_history_count=4,
        rainfall_mm=45.0,
        weather_condition="Storm",
        population_density=15000,
    )
    result = agent.evaluate_severity(input_data)
    assert result.priority_score >= 80.0
    assert result.risk_level == "CRITICAL"
    assert result.criticality == "Immediate Action Required"
    assert result.recommended_sla_hours == 12
    assert len(result.explainable_ai_reasons) >= 4


def test_severity_agent_low_calculation():
    agent = SeverityAIAgent()
    input_data = SeverityAgentInput(
        hazard_type="Minor Crack",
        hazard_size_sq_m=0.1,
        road_category="Local Street",
        traffic_density="Low",
        school_distance_meters=2000.0,
        hospital_distance_meters=3000.0,
        accident_history_count=0,
        rainfall_mm=0.0,
        weather_condition="Clear",
        population_density=1000,
    )
    result = agent.evaluate_severity(input_data)
    assert result.priority_score < 40.0
    assert result.risk_level == "LOW"
    assert result.criticality == "Routine"
    assert result.recommended_sla_hours == 72


def test_priority_api_endpoint():
    payload = {
        "hazard_case_id": "HZ-TEST-99",
        "hazard_type": "Pothole",
        "hazard_size_sq_m": 1.8,
        "road_category": "Arterial Road",
        "traffic_density": "High",
        "school_distance_meters": 100.0,
        "hospital_distance_meters": 300.0,
        "accident_history_count": 2,
        "rainfall_mm": 20.0,
        "weather_condition": "Heavy Rain",
        "population_density": 9500,
    }
    response = client.post("/api/v1/priorities/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "priority_score" in data
    assert "priority_level" in data
    assert "criticality" in data
    assert "reasoning" in data
    assert len(data["reasoning"]) > 0
