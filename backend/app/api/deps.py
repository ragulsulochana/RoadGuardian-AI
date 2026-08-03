from collections.abc import AsyncGenerator, Callable
from uuid import UUID

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.db import get_db_session
from backend.app.core.exceptions import AuthenticationError, AuthorizationError
from backend.app.core.redis import get_redis_client
from backend.app.core.security import decode_access_token
from backend.app.schemas.auth import AuthenticatedUser
from backend.app.services.auth_service import AuthService
from backend.app.services.user_service import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login/access-token")


async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db_session():
        yield session


def get_auth_service(
    session: AsyncSession = Depends(db_session),
) -> AuthService:
    return AuthService(session)


def get_user_service(
    session: AsyncSession = Depends(db_session),
) -> UserService:
    return UserService(session)


async def get_current_user(
    request: Request,
    authorization: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthenticatedUser:
    try:
        payload = decode_access_token(authorization)
    except JWTError as exc:
        raise AuthenticationError("Invalid access token.") from exc

    token_jti = payload.token_id
    redis = get_redis_client()
    if redis is not None and await redis.exists(f"access_revoke:{token_jti}"):
        raise AuthenticationError("Token has been revoked.")

    user = await auth_service.get_authenticated_user(UUID(payload.subject))
    if user is None:
        raise AuthenticationError("User account not found.")

    request.state.user_id = str(user.id)
    request.state.organization_id = str(user.organization_id)
    request.state.roles = user.roles
    request.state.token_id = payload.token_id
    request.state.token_expires_at = payload.expires_at
    return user


def require_roles(*required_roles: str) -> Callable[[AuthenticatedUser], AuthenticatedUser]:
    async def role_dependency(
        current_user: AuthenticatedUser = Depends(get_current_user),
    ) -> AuthenticatedUser:
        if not set(required_roles).intersection(current_user.roles):
            raise AuthorizationError("Insufficient permissions for this operation.")
        return current_user

    return role_dependency


def rate_limiter(limit: int = 10, window_seconds: int = 60):
    async def rate_limit_dependency(request: Request):
        client_ip = request.client.host if request.client else "127.0.0.1"
        key = f"rate_limit:{request.url.path}:{client_ip}"
        redis = get_redis_client()
        if redis is not None:
            current_count = await redis.incr(key)
            if current_count == 1:
                await redis.expire(key, window_seconds)
            if current_count > limit:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Rate limit exceeded.",
                )

    return rate_limit_dependency


async def get_request_id(x_request_id: str | None = Header(default=None)) -> str | None:
    return x_request_id
