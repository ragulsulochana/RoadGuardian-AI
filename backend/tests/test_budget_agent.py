import io
from fastapi.testclient import TestClient
from backend.app.main import app
from ai_services_budget import MunicipalBudgetAIAgent

client = TestClient(app)


def test_budget_agent_direct_analysis():
    agent = MunicipalBudgetAIAgent()
    fake_pdf_content = b"%PDF-1.4 FY 2026-2027 Municipal Budget Document Roads Engineering Allocation"
    result = agent.analyze_budget_pdf(fake_pdf_content, filename="test_budget.pdf")

    assert result.financial_year == "FY 2026-2027"
    assert result.total_budget_allocated > 0
    assert result.road_maintenance_budget > 0
    assert len(result.departments) >= 4
    assert len(result.llm_executive_summary) > 0


def test_budget_upload_pdf_api():
    fake_pdf_bytes = b"%PDF-1.4 FY 2026-2027 Municipal Budget Document Roads Engineering Allocation"
    file = ("municipal_budget_2026.pdf", io.BytesIO(fake_pdf_bytes), "application/pdf")
    response = client.post("/api/v1/budget/upload-pdf", files={"file": file})

    assert response.status_code == 200
    data = response.json()
    assert "financial_year" in data
    assert "road_maintenance_budget" in data
    assert "llm_executive_summary" in data
    assert len(data["departments"]) >= 4


def test_budget_overview_api():
    response = client.get("/api/v1/budget/overview")
    assert response.status_code == 200
    data = response.json()
    assert "total_budget_allocated" in data
    assert "overall_utilization_percentage" in data
