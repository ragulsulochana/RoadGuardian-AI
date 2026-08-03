from uuid import UUID
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.database.models import Complaint
from backend.database.enums import ComplaintStatus


class ComplaintRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, complaint: Complaint) -> Complaint:
        self.session.add(complaint)
        await self.session.flush()
        return complaint

    async def update(self, complaint: Complaint) -> Complaint:
        await self.session.flush()
        return complaint

    async def delete(self, complaint: Complaint) -> None:
        complaint.is_deleted = True
        await self.session.flush()

    async def get_by_id(self, complaint_id: UUID) -> Complaint | None:
        stmt = (
            select(Complaint)
            .options(selectinload(Complaint.media_assets))
            .where(Complaint.id == complaint_id, Complaint.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_tracking_code(self, tracking_code: str) -> Complaint | None:
        stmt = (
            select(Complaint)
            .options(selectinload(Complaint.media_assets))
            .where(Complaint.tracking_code == tracking_code, Complaint.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user(
        self,
        user_id: UUID,
        limit: int = 20,
        offset: int = 0,
        status: ComplaintStatus | None = None,
        search: str | None = None,
    ) -> tuple[list[Complaint], int]:
        stmt = (
            select(Complaint)
            .options(selectinload(Complaint.media_assets))
            .where(Complaint.submitted_by_user_id == user_id, Complaint.is_deleted == False)
        )
        if status is not None:
            stmt = stmt.where(Complaint.status == status)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(or_(Complaint.title.ilike(pattern), Complaint.description.ilike(pattern)))

        count_stmt = select(func.count(Complaint.id)).where(
            Complaint.submitted_by_user_id == user_id, Complaint.is_deleted == False
        )
        if status is not None:
            count_stmt = count_stmt.where(Complaint.status == status)

        stmt = stmt.order_by(Complaint.created_at.desc()).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        total = await self.session.scalar(count_stmt) or 0
        return list(result.scalars().all()), total

    async def list_filtered(
        self,
        organization_id: UUID,
        limit: int = 20,
        offset: int = 0,
        status: ComplaintStatus | None = None,
        ward_id: UUID | None = None,
        search: str | None = None,
        sort_by: str = "created_at_desc",
    ) -> tuple[list[Complaint], int]:
        stmt = (
            select(Complaint)
            .options(selectinload(Complaint.media_assets))
            .where(Complaint.organization_id == organization_id, Complaint.is_deleted == False)
        )
        if status is not None:
            stmt = stmt.where(Complaint.status == status)
        if ward_id is not None:
            stmt = stmt.where(Complaint.ward_id == ward_id)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(or_(Complaint.title.ilike(pattern), Complaint.description.ilike(pattern)))

        count_stmt = select(func.count(Complaint.id)).where(
            Complaint.organization_id == organization_id, Complaint.is_deleted == False
        )
        if status is not None:
            count_stmt = count_stmt.where(Complaint.status == status)
        if ward_id is not None:
            count_stmt = count_stmt.where(Complaint.ward_id == ward_id)

        if sort_by == "created_at_asc":
            stmt = stmt.order_by(Complaint.created_at.asc())
        else:
            stmt = stmt.order_by(Complaint.created_at.desc())

        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        total = await self.session.scalar(count_stmt) or 0
        return list(result.scalars().all()), total
