from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.common import PaginatedResponse, PaginationMeta
from backend.app.schemas.hazard import (
    HazardCategoryResponse,
    HazardDetectionCreate,
    HazardDetectionResponse,
    HazardCaseResponse,
)
from backend.app.services.hazard_service import HazardService

router = APIRouter()


@router.get("/categories", response_model=list[HazardCategoryResponse])
async def list_hazard_categories(
    session: AsyncSession = Depends(db_session),
):
    service = HazardService(session)
    return await service.get_categories()


@router.post("/detections", response_model=HazardDetectionResponse, status_code=status.HTTP_201_CREATED)
async def record_hazard_detection(
    payload: HazardDetectionCreate,
    session: AsyncSession = Depends(db_session),
):
    service = HazardService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.record_detection(org_id, payload)


@router.get("/cases", response_model=PaginatedResponse[HazardCaseResponse])
async def list_hazard_cases(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(db_session),
):
    service = HazardService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    offset = (page - 1) * page_size
    items, total = await service.list_cases(org_id, limit=page_size, offset=offset)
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


@router.get("/cases/{case_id}", response_model=HazardCaseResponse)
async def get_hazard_case(
    case_id: UUID,
    session: AsyncSession = Depends(db_session),
):
    service = HazardService(session)
    case = await service.get_case_by_id(case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hazard case not found")
    return case
