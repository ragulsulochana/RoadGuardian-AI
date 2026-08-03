from math import ceil
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.exceptions import ConflictError, NotFoundError
from backend.app.core.security import get_password_hash
from backend.app.repositories.role_repository import RoleRepository
from backend.app.repositories.user_repository import UserRepository
from backend.app.schemas.common import PaginatedResponse, PaginationMeta
from backend.app.schemas.role import RoleRead
from backend.app.schemas.user import AdminUserCreateRequest, UserRead
from backend.database.enums import VerificationStatus
from backend.database.models import User


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.user_repository = UserRepository(session)
        self.role_repository = RoleRepository(session)

    async def list_roles(self) -> list[RoleRead]:
        roles = await self.role_repository.list_roles()
        return [RoleRead.model_validate(role) for role in roles]

    async def list_users(self, page: int, page_size: int) -> PaginatedResponse[UserRead]:
        offset = (page - 1) * page_size
        users, total = await self.user_repository.list_users(offset=offset, limit=page_size)
        return PaginatedResponse[UserRead](
            items=[self._to_user_read(user) for user in users],
            meta=PaginationMeta(
                page=page,
                page_size=page_size,
                total_items=total,
                total_pages=max(ceil(total / page_size), 1),
            ),
        )

    async def create_user(self, payload: AdminUserCreateRequest, actor_user_id: UUID) -> UserRead:
        existing_user = await self.user_repository.get_by_email(payload.email)
        if existing_user is not None:
            raise ConflictError("A user with this email already exists.")

        organization = await self.user_repository.get_organization_by_code(payload.organization_code)
        if organization is None:
            raise NotFoundError("Organization not found.")

        roles = await self.role_repository.get_roles_by_keys(payload.role_keys)
        if len(roles) != len(payload.role_keys):
            raise NotFoundError("One or more roles do not exist.")

        user = User(
            organization_id=organization.id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            phone=payload.phone,
            password_hash=get_password_hash(payload.password),
            language_code=payload.language_code,
            user_type=payload.user_type,
            verification_status=VerificationStatus.VERIFIED,
            created_by_user_id=actor_user_id,
            updated_by_user_id=actor_user_id,
        )
        await self.user_repository.create_user(user)
        await self.user_repository.assign_roles(user, roles, actor_user_id=actor_user_id)
        await self.session.commit()
        refreshed_user = await self.user_repository.get_by_id(user.id)
        return self._to_user_read(refreshed_user)

    @staticmethod
    def _to_user_read(user: User) -> UserRead:
        return UserRead(
            id=user.id,
            organization_id=user.organization_id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            phone=user.phone,
            user_type=user.user_type.value,
            status=user.status.value,
            verification_status=user.verification_status.value,
            roles=[user_role.role.key for user_role in user.user_roles],
        )
