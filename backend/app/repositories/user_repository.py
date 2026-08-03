from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.database.models import Organization, Role, User, UserRole


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.user_roles).selectinload(UserRole.role))
            .where(func.lower(User.email) == email.lower())
            .where(User.is_deleted.is_(False))
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.user_roles).selectinload(UserRole.role))
            .where(User.id == user_id)
            .where(User.is_deleted.is_(False))
        )
        return result.scalar_one_or_none()

    async def list_users(self, offset: int, limit: int) -> tuple[list[User], int]:
        total_result = await self.session.execute(select(func.count(User.id)).where(User.is_deleted.is_(False)))
        total = int(total_result.scalar_one())

        result = await self.session.execute(
            select(User)
            .options(selectinload(User.user_roles).selectinload(UserRole.role))
            .where(User.is_deleted.is_(False))
            .order_by(User.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_organization_by_code(self, code: str) -> Organization | None:
        result = await self.session.execute(
            select(Organization).where(Organization.code == code).where(Organization.is_deleted.is_(False))
        )
        return result.scalar_one_or_none()

    async def create_user(self, user: User) -> User:
        self.session.add(user)
        await self.session.flush()
        return user

    async def assign_roles(self, user: User, roles: list[Role], actor_user_id: UUID | None = None) -> None:
        for role in roles:
            self.session.add(
                UserRole(
                    user_id=user.id,
                    role_id=role.id,
                    assigned_by_user_id=actor_user_id,
                )
            )
        await self.session.flush()
