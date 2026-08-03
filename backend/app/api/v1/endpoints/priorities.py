from fastapi import APIRouter, Depends

from backend.app.schemas.analytics import PriorityCalculationRequest, PriorityCalculationResponse
from backend.app.services.priority_service import PriorityService

router = APIRouter()


@router.post("/calculate", response_model=PriorityCalculationResponse)
async def calculate_priority(
    payload: PriorityCalculationRequest,
):
    service = PriorityService()
    return service.calculate_priority(payload)
