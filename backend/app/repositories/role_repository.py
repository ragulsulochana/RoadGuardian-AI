from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import Role


class RoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_roles(self) -> list[Role]:
        result = await self.session.execute(select(Role).order_by(Role.name.asc()))
        return list(result.scalars().all())

    async def get_roles_by_keys(self, keys: list[str]) -> list[Role]:
        result = await self.session.execute(select(Role).where(Role.key.in_(keys)))
        return list(result.scalars().all())
