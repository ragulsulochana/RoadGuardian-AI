from uuid import UUID
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.dispatch import DispatchRecommendationRequest, DispatchRecommendationResponse
from backend.app.services.dispatch_service import DispatchService

router = APIRouter()


@router.post("/recommendations", response_model=DispatchRecommendationResponse)
async def get_dispatch_recommendations(
    payload: DispatchRecommendationRequest,
    session: AsyncSession = Depends(db_session),
):
    service = DispatchService(session)
    return await service.get_dispatch_recommendation(payload)


@router.post("/assign", response_model=DispatchRecommendationResponse)
async def confirm_dispatch_assignment(
    payload: DispatchRecommendationRequest,
    session: AsyncSession = Depends(db_session),
):
    service = DispatchService(session)
    return await service.get_dispatch_recommendation(payload)


@router.post("/queue/rank")
async def rank_priority_queue(
    tickets: List[Dict[str, Any]],
    session: AsyncSession = Depends(db_session),
):
    service = DispatchService(session)
    return await service.rank_priority_queue(tickets)
