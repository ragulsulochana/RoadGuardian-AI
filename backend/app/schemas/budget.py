from pydantic import BaseModel, Field
from typing import List


class DepartmentBudgetDTO(BaseModel):
    department_name: str
    allocated_fund: float
    spent_fund: float
    remaining_fund: float
    utilization_percentage: float


class MunicipalBudgetAnalysisResponse(BaseModel):
    financial_year: str
    organization_name: str
    total_budget_allocated: float
    total_budget_spent: float
    total_remaining_budget: float
    road_maintenance_budget: float
    overall_utilization_percentage: float
    departments: List[DepartmentBudgetDTO]
    llm_executive_summary: str
    spending_recommendations: List[str]
