from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import HazardCase, HazardDetection, HazardCategory


class HazardRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_categories(self) -> list[HazardCategory]:
        stmt = select(HazardCategory)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_category_by_code(self, code: str) -> HazardCategory | None:
        stmt = select(HazardCategory).where(HazardCategory.code == code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_detection(self, detection: HazardDetection) -> HazardDetection:
        self.session.add(detection)
        await self.session.flush()
        return detection

    async def create_case(self, case: HazardCase) -> HazardCase:
        self.session.add(case)
        await self.session.flush()
        return case

    async def get_case_by_id(self, case_id: UUID) -> HazardCase | None:
        stmt = select(HazardCase).where(HazardCase.id == case_id, HazardCase.is_deleted == False)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_cases(
        self, organization_id: UUID, limit: int = 50, offset: int = 0
    ) -> tuple[list[HazardCase], int]:
        stmt = (
            select(HazardCase)
            .where(HazardCase.organization_id == organization_id, HazardCase.is_deleted == False)
            .order_by(HazardCase.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        count_stmt = (
            select(func.count(HazardCase.id))
            .where(HazardCase.organization_id == organization_id, HazardCase.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        total = await self.session.scalar(count_stmt) or 0
        return list(result.scalars().all()), total
