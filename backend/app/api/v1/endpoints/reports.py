from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session, get_current_user
from backend.app.schemas.auth import AuthenticatedUser
from backend.app.schemas.common import PaginatedResponse, PaginationMeta
from backend.app.schemas.report import (
    ComplaintCreate,
    ComplaintUpdate,
    ComplaintResponse,
    ComplaintStatusUpdate,
    ComplaintStatusTrackingResponse,
)
from backend.app.services.report_service import ReportService
from backend.database.enums import ComplaintStatus

router = APIRouter()


@router.post("", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
async def create_complaint(
    payload: ComplaintCreate,
    session: AsyncSession = Depends(db_session),
):
    report_service = ReportService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await report_service.create_complaint(org_id, payload)


@router.put("/{report_id}", response_model=ComplaintResponse)
async def update_complaint(
    report_id: UUID,
    payload: ComplaintUpdate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    updated = await service.update_complaint(report_id, payload, user_id=current_user.id)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found or insufficient permissions to modify.",
        )
    return updated


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_complaint(
    report_id: UUID,
    current_user: AuthenticatedUser = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    deleted = await service.delete_complaint(report_id, user_id=current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found or insufficient permissions to delete.",
        )
    return None


@router.get("/track/{tracking_code}", response_model=ComplaintResponse)
async def track_complaint(
    tracking_code: str,
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    report = await service.get_by_tracking_code(tracking_code)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    return report


@router.get("/track/{tracking_code}/timeline", response_model=ComplaintStatusTrackingResponse)
async def track_complaint_timeline(
    tracking_code: str,
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    timeline = await service.get_tracking_timeline(tracking_code)
    if not timeline:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint tracking code not found")
    return timeline


@router.get("/history/my", response_model=PaginatedResponse[ComplaintResponse])
async def get_my_complaint_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: ComplaintStatus | None = Query(default=None),
    search: str | None = Query(default=None),
    current_user: AuthenticatedUser = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    offset = (page - 1) * page_size
    items, total = await service.list_user_history(
        user_id=current_user.id, limit=page_size, offset=offset, status=status, search=search
    )
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1
    return PaginatedResponse(
        items=items,
        meta=PaginationMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
        ),
    )


@router.get("/{report_id}/status")
async def get_complaint_status(
    report_id: UUID,
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    report = await service.get_by_id(report_id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    return {
        "complaint_id": report.id,
        "tracking_code": report.tracking_code,
        "status": report.status,
        "updated_at": report.updated_at,
    }


@router.get("/{report_id}", response_model=ComplaintResponse)
async def get_complaint_by_id(
    report_id: UUID,
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    report = await service.get_by_id(report_id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    return report


@router.get("", response_model=PaginatedResponse[ComplaintResponse])
async def list_all_complaints(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: ComplaintStatus | None = Query(default=None),
    ward_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="created_at_desc", regex="^(created_at_desc|created_at_asc)$"),
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    offset = (page - 1) * page_size
    items, total = await service.list_filtered_complaints(
        organization_id=org_id,
        limit=page_size,
        offset=offset,
        status=status,
        ward_id=ward_id,
        search=search,
        sort_by=sort_by,
    )
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1
    return PaginatedResponse(
        items=items,
        meta=PaginationMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
        ),
    )


@router.patch("/{report_id}/status", response_model=ComplaintResponse)
async def update_complaint_status(
    report_id: UUID,
    payload: ComplaintStatusUpdate,
    session: AsyncSession = Depends(db_session),
):
    service = ReportService(session)
    updated = await service.update_status(report_id, payload)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    return updated
