from fastapi.testclient import TestClient
from backend.app.main import app
from ai_services_analytics import AnalyticsAIAgent

client = TestClient(app)


def test_analytics_agent_direct():
    agent = AnalyticsAIAgent()
    result = agent.generate_full_dashboard()

    assert result.total_complaints > 0
    assert result.completed_complaints > 0
    assert result.pending_complaints > 0
    assert result.critical_hazards > 0
    assert len(result.engineers_performance) >= 4
    assert len(result.ward_heatmaps) >= 4
    assert len(result.monthly_trends) >= 6
    assert result.budget_utilization_percentage > 0


def test_full_analytics_dashboard_api():
    response = client.get("/api/v1/analytics/dashboard/full")
    assert response.status_code == 200
    data = response.json()
    assert "total_complaints" in data
    assert "engineers_performance" in data
    assert "ward_heatmaps" in data
    assert "monthly_trends" in data
    assert len(data["engineers_performance"]) >= 4
