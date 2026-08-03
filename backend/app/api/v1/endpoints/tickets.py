from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session, get_current_user
from backend.app.schemas.auth import AuthenticatedUser
from backend.app.schemas.common import PaginatedResponse, PaginationMeta
from backend.app.schemas.ticket import (
    RepairTicketCreate,
    RepairTicketResponse,
    TicketAssignRequest,
    TicketAssignmentResponse,
    TicketStatusPatch,
    ClosureEvidenceCreate,
    AutoGenerateTicketRequest,
    AutoGenerateTicketResponse,
)
from backend.app.services.ticket_service import TicketService

router = APIRouter()


@router.post("/auto-generate", response_model=AutoGenerateTicketResponse, status_code=status.HTTP_201_CREATED)
async def auto_generate_ticket(
    payload: AutoGenerateTicketRequest,
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    return await service.auto_generate_ticket(payload)


@router.get("/{ticket_id}/pdf")
async def download_ticket_pdf_report(
    ticket_id: UUID,
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    pdf_bytes = await service.generate_ticket_pdf_report(ticket_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=work_order_{ticket_id}.pdf"},
    )


@router.post("", response_model=RepairTicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: RepairTicketCreate,
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.create_ticket(org_id, payload)


@router.get("", response_model=PaginatedResponse[RepairTicketResponse])
async def list_tickets(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    offset = (page - 1) * page_size
    items, total = await service.list_tickets(org_id, limit=page_size, offset=offset)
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


@router.get("/{ticket_id}", response_model=RepairTicketResponse)
async def get_ticket_by_id(
    ticket_id: UUID,
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    ticket = await service.get_by_id(ticket_id)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return ticket


@router.patch("/{ticket_id}/assign", response_model=TicketAssignmentResponse)
async def assign_ticket(
    ticket_id: UUID,
    payload: TicketAssignRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    assignment = await service.assign_ticket(ticket_id, payload, current_user.id)
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return assignment


@router.patch("/{ticket_id}/status", response_model=RepairTicketResponse)
async def update_ticket_status(
    ticket_id: UUID,
    payload: TicketStatusPatch,
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    updated = await service.update_status(ticket_id, payload)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return updated


@router.post("/{ticket_id}/closure-evidence", response_model=RepairTicketResponse)
async def submit_closure_evidence(
    ticket_id: UUID,
    payload: ClosureEvidenceCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
):
    service = TicketService(session)
    updated = await service.submit_closure_evidence(ticket_id, payload, current_user.id)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return updated
