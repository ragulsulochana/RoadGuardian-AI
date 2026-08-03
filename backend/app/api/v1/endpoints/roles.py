from fastapi import APIRouter, Depends

from backend.app.api.deps import get_current_user, get_user_service, require_roles
from backend.app.schemas.role import RoleRead
from backend.app.services.user_service import UserService

router = APIRouter()


@router.get("", response_model=list[RoleRead], dependencies=[Depends(require_roles("admin", "supervisor"))])
async def list_roles(
    _: object = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> list[RoleRead]:
    return await user_service.list_roles()
