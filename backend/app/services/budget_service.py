from uuid import UUID
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.schemas.budget import MunicipalBudgetAnalysisResponse, DepartmentBudgetDTO
from backend.app.services.ai_services_budget import MunicipalBudgetAIAgent


class BudgetService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.agent = MunicipalBudgetAIAgent()

    async def analyze_pdf_budget(
        self, organization_id: UUID, file: UploadFile
    ) -> MunicipalBudgetAnalysisResponse:
        contents = await file.read()
        filename = file.filename or "budget.pdf"
        result = self.agent.analyze_budget_pdf(contents, filename=filename)

        departments_dto = [
            DepartmentBudgetDTO(
                department_name=d.department_name,
                allocated_fund=d.allocated_fund,
                spent_fund=d.spent_fund,
                remaining_fund=d.remaining_fund,
                utilization_percentage=d.utilization_percentage,
            )
            for d in result.departments
        ]

        return MunicipalBudgetAnalysisResponse(
            financial_year=result.financial_year,
            organization_name=result.organization_name,
            total_budget_allocated=result.total_budget_allocated,
            total_budget_spent=result.total_budget_spent,
            total_remaining_budget=result.total_remaining_budget,
            road_maintenance_budget=result.road_maintenance_budget,
            overall_utilization_percentage=result.overall_utilization_percentage,
            departments=departments_dto,
            llm_executive_summary=result.llm_executive_summary,
            spending_recommendations=result.spending_recommendations,
        )

    async def get_budget_overview(
        self, organization_id: UUID
    ) -> MunicipalBudgetAnalysisResponse:
        dummy_bytes = b"FY 2026-2027 Municipal Budget Document Roads Engineering Allocation"
        result = self.agent.analyze_budget_pdf(dummy_bytes, filename="active_budget.pdf")

        departments_dto = [
            DepartmentBudgetDTO(
                department_name=d.department_name,
                allocated_fund=d.allocated_fund,
                spent_fund=d.spent_fund,
                remaining_fund=d.remaining_fund,
                utilization_percentage=d.utilization_percentage,
            )
            for d in result.departments
        ]

        return MunicipalBudgetAnalysisResponse(
            financial_year=result.financial_year,
            organization_name=result.organization_name,
            total_budget_allocated=result.total_budget_allocated,
            total_budget_spent=result.total_budget_spent,
            total_remaining_budget=result.total_remaining_budget,
            road_maintenance_budget=result.road_maintenance_budget,
            overall_utilization_percentage=result.overall_utilization_percentage,
            departments=departments_dto,
            llm_executive_summary=result.llm_executive_summary,
            spending_recommendations=result.spending_recommendations,
        )
