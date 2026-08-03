from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.schemas.cost import CostEstimateCreate, CostEstimateResponse, RepairQuotationDTOResponse, CostLineItemDTO
from backend.app.services.ai_services_cost import CostEstimationAIAgent, CostEstimationInput
from backend.database.models import CostEstimate
from backend.database.enums import CostEstimateStatus


class CostService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.agent = CostEstimationAIAgent()

    async def generate_ai_quotation(
        self, payload: CostEstimateCreate
    ) -> RepairQuotationDTOResponse:
        agent_input = CostEstimationInput(
            hazard_type=payload.hazard_type,
            hazard_size_sq_m=payload.hazard_size_sq_m,
            depth_meters=payload.depth_meters,
            urgency_level=payload.urgency_level,
        )
        quotation = self.agent.generate_quotation(agent_input)

        # Separate materials, labor, machinery
        material_cost = sum(i.total_cost for i in quotation.line_items if i.item_category in ["Concrete", "Asphalt", "Paint", "Steel"])
        labor_cost = sum(i.total_cost for i in quotation.line_items if i.item_category == "Labor")
        equipment_cost = sum(i.total_cost for i in quotation.line_items if i.item_category in ["Machinery", "Transport", "Fuel"])

        cost_estimate = CostEstimate(
            hazard_case_id=payload.hazard_case_id,
            estimated_labor_cost=labor_cost,
            estimated_material_cost=material_cost,
            estimated_equipment_cost=equipment_cost,
            contingency_cost=quotation.contingency_cost,
            total_estimated_cost=quotation.total_estimated_cost,
            status=CostEstimateStatus.ESTIMATED,
        )
        self.session.add(cost_estimate)
        await self.session.flush()
        await self.session.commit()

        line_items_dto = [
            CostLineItemDTO(
                item_category=item.item_category,
                description=item.description,
                quantity=item.quantity,
                unit=item.unit,
                unit_rate=item.unit_rate,
                total_cost=item.total_cost,
            )
            for item in quotation.line_items
        ]

        return RepairQuotationDTOResponse(
            quotation_id=quotation.quotation_id,
            hazard_case_id=payload.hazard_case_id,
            hazard_type=quotation.hazard_type,
            hazard_size_sq_m=quotation.hazard_size_sq_m,
            estimated_repair_time_hours=quotation.estimated_repair_time_hours,
            line_items=line_items_dto,
            subtotal_cost=quotation.subtotal_cost,
            contingency_cost=quotation.contingency_cost,
            tax_cost=quotation.tax_cost,
            total_estimated_cost=quotation.total_estimated_cost,
            currency=quotation.currency,
        )
