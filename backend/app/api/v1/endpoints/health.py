from fastapi import APIRouter, Depends

from backend.app.schemas.common import HealthCheckResponse
from backend.app.services.health_service import HealthService
from backend.app.api.deps import db_session
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/live", response_model=HealthCheckResponse)
async def liveness() -> HealthCheckResponse:
    return HealthCheckResponse(status="ok", database="unknown", redis="unknown")


@router.get("/ready", response_model=HealthCheckResponse)
async def readiness(session: AsyncSession = Depends(db_session)) -> HealthCheckResponse:
    health_service = HealthService(session)
    return await health_service.readiness()
