from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.cost import CostEstimateCreate, RepairQuotationDTOResponse
from backend.app.services.cost_service import CostService

router = APIRouter()


@router.post("/quotation", response_model=RepairQuotationDTOResponse)
async def generate_repair_quotation(
    payload: CostEstimateCreate,
    session: AsyncSession = Depends(db_session),
):
    service = CostService(session)
    return await service.generate_ai_quotation(payload)


@router.post("/estimate", response_model=RepairQuotationDTOResponse)
async def calculate_cost_estimate(
    payload: CostEstimateCreate,
    session: AsyncSession = Depends(db_session),
):
    service = CostService(session)
    return await service.generate_ai_quotation(payload)
