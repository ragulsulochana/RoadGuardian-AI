from fastapi import APIRouter, Depends, Query, status

from backend.app.api.deps import get_current_user, get_user_service, require_roles
from backend.app.schemas.auth import AuthenticatedUser
from backend.app.schemas.common import PaginatedResponse
from backend.app.schemas.user import AdminUserCreateRequest, UserRead
from backend.app.services.user_service import UserService

router = APIRouter()


@router.get("/me", response_model=AuthenticatedUser)
async def get_my_profile(
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> AuthenticatedUser:
    return current_user


@router.get(
    "",
    response_model=PaginatedResponse[UserRead],
    dependencies=[Depends(require_roles("admin", "supervisor"))],
)
async def list_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user_service: UserService = Depends(get_user_service),
) -> PaginatedResponse[UserRead]:
    return await user_service.list_users(page=page, page_size=page_size)


@router.post(
    "",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin"))],
)
async def create_user(
    payload: AdminUserCreateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UserRead:
    return await user_service.create_user(payload=payload, actor_user_id=current_user.id)
