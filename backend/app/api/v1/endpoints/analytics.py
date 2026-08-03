from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.analytics import DashboardOverviewResponse, FullAnalyticsDashboardResponse
from backend.app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/dashboard/full", response_model=FullAnalyticsDashboardResponse)
async def get_full_analytics_dashboard(
    session: AsyncSession = Depends(db_session),
):
    service = AnalyticsService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.get_full_analytics_dashboard(org_id)


@router.get("/dashboard/overview", response_model=DashboardOverviewResponse)
async def get_dashboard_overview(
    session: AsyncSession = Depends(db_session),
):
    service = AnalyticsService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.get_dashboard_overview(org_id)
