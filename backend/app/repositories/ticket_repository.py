from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import RepairTicket, TicketAssignment, RepairClosureEvidence


class TicketRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_ticket(self, ticket: RepairTicket) -> RepairTicket:
        self.session.add(ticket)
        await self.session.flush()
        return ticket

    async def get_by_id(self, ticket_id: UUID) -> RepairTicket | None:
        stmt = select(RepairTicket).where(RepairTicket.id == ticket_id, RepairTicket.is_deleted == False)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_tickets(
        self, organization_id: UUID, limit: int = 50, offset: int = 0
    ) -> tuple[list[RepairTicket], int]:
        stmt = (
            select(RepairTicket)
            .where(RepairTicket.organization_id == organization_id, RepairTicket.is_deleted == False)
            .order_by(RepairTicket.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        count_stmt = (
            select(func.count(RepairTicket.id))
            .where(RepairTicket.organization_id == organization_id, RepairTicket.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        total = await self.session.scalar(count_stmt) or 0
        return list(result.scalars().all()), total

    async def create_assignment(self, assignment: TicketAssignment) -> TicketAssignment:
        self.session.add(assignment)
        await self.session.flush()
        return assignment

    async def create_closure_evidence(self, evidence: RepairClosureEvidence) -> RepairClosureEvidence:
        self.session.add(evidence)
        await self.session.flush()
        return evidence
