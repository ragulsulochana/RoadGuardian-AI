from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.notification import (
    NotificationCreate,
    NotificationResponse,
    OmnichannelDispatchRequest,
    OmnichannelDispatchResponse,
)
from backend.app.services.notification_service import NotificationService

router = APIRouter()


@router.post("/dispatch", response_model=OmnichannelDispatchResponse, status_code=status.HTTP_201_CREATED)
async def dispatch_omnichannel_notification(
    payload: OmnichannelDispatchRequest,
    session: AsyncSession = Depends(db_session),
):
    service = NotificationService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.dispatch_omnichannel_notification(org_id, payload)


@router.post("", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
async def send_notification(
    payload: NotificationCreate,
    session: AsyncSession = Depends(db_session),
):
    service = NotificationService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.send_notification(org_id, payload)


@router.get("", response_model=list[NotificationResponse])
async def list_notifications(
    session: AsyncSession = Depends(db_session),
):
    service = NotificationService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.list_notifications(org_id)
