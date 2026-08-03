from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import MediaAsset


class MediaRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, media_asset: MediaAsset) -> MediaAsset:
        self.session.add(media_asset)
        await self.session.flush()
        return media_asset

    async def get_by_id(self, media_id: UUID) -> MediaAsset | None:
        stmt = select(MediaAsset).where(MediaAsset.id == media_id, MediaAsset.is_deleted == False)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_ids(self, media_ids: list[UUID]) -> list[MediaAsset]:
        if not media_ids:
            return []
        stmt = select(MediaAsset).where(MediaAsset.id.in_(media_ids), MediaAsset.is_deleted == False)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
