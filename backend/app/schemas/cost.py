from uuid import UUID
from pydantic import BaseModel, Field


class CostEstimateCreate(BaseModel):
    hazard_case_id: UUID
    hazard_type: str = "Pothole"
    hazard_size_sq_m: float = Field(default=2.0, ge=0.1)
    depth_meters: float = Field(default=0.1, ge=0.01)
    urgency_level: str = "HIGH"
    contingency_percentage: float = Field(default=10.0, ge=0.0, le=100.0)


class CostLineItemDTO(BaseModel):
    item_category: str
    description: str
    quantity: float
    unit: str
    unit_rate: float
    total_cost: float


class RepairQuotationDTOResponse(BaseModel):
    quotation_id: str
    hazard_case_id: UUID | None = None
    hazard_type: str
    hazard_size_sq_m: float
    estimated_repair_time_hours: float
    line_items: list[CostLineItemDTO]
    subtotal_cost: float
    contingency_cost: float
    tax_cost: float
    total_estimated_cost: float
    currency: str = "INR"


class CostEstimateResponse(BaseModel):
    id: UUID
    hazard_case_id: UUID
    estimated_labor_cost: float
    estimated_material_cost: float
    estimated_equipment_cost: float
    contingency_cost: float
    total_estimated_cost: float
    currency: str = "INR"

    class Config:
        from_attributes = True
