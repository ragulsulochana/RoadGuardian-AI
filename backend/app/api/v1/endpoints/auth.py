from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from backend.app.api.deps import get_auth_service, get_current_user, rate_limiter, require_roles
from backend.app.schemas.auth import (
    AccessTokenRefreshRequest,
    AuthenticatedUser,
    LoginResponse,
    LogoutResponse,
    RegisterCitizenRequest,
    RegisterEngineerRequest,
    RegisterAdminRequest,
    CitizenLoginRequest,
    EngineerLoginRequest,
    AdminLoginRequest,
    SendOTPRequest,
    VerifyOTPRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from backend.app.services.auth_service import AuthService

router = APIRouter()


# ---------------------------------------------------------
# Registrations
# ---------------------------------------------------------
@router.post(
    "/register/citizen",
    response_model=AuthenticatedUser,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limiter(limit=5, window_seconds=60))],
)
async def register_citizen(
    payload: RegisterCitizenRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthenticatedUser:
    return await auth_service.register_citizen(payload)


@router.post(
    "/register/engineer",
    response_model=AuthenticatedUser,
    status_code=status.HTTP_201_CREATED,
)
async def register_engineer(
    payload: RegisterEngineerRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthenticatedUser:
    return await auth_service.register_engineer(payload)


@router.post(
    "/register/admin",
    response_model=AuthenticatedUser,
    status_code=status.HTTP_201_CREATED,
)
async def register_admin(
    payload: RegisterAdminRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthenticatedUser:
    return await auth_service.register_admin(payload)


# ---------------------------------------------------------
# Role-Specific Logins
# ---------------------------------------------------------
@router.post(
    "/login/citizen",
    response_model=LoginResponse,
    dependencies=[Depends(rate_limiter(limit=5, window_seconds=60))],
)
async def login_citizen(
    request: Request,
    payload: CitizenLoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> LoginResponse:
    return await auth_service.login_citizen(
        payload=payload,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


@router.post(
    "/login/engineer",
    response_model=LoginResponse,
    dependencies=[Depends(rate_limiter(limit=5, window_seconds=60))],
)
async def login_engineer(
    request: Request,
    payload: EngineerLoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> LoginResponse:
    return await auth_service.login_engineer(
        payload=payload,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


@router.post(
    "/login/admin",
    response_model=LoginResponse,
    dependencies=[Depends(rate_limiter(limit=5, window_seconds=60))],
)
async def login_admin(
    request: Request,
    payload: AdminLoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> LoginResponse:
    return await auth_service.login_admin(
        payload=payload,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


@router.post("/login/access-token", response_model=LoginResponse)
async def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthService = Depends(get_auth_service),
) -> LoginResponse:
    return await auth_service.login(
        username=form_data.username,
        password=form_data.password,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


# ---------------------------------------------------------
# OTP Verification
# ---------------------------------------------------------
@router.post(
    "/otp/send",
    dependencies=[Depends(rate_limiter(limit=3, window_seconds=60))],
)
async def send_otp(
    payload: SendOTPRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return await auth_service.send_otp(payload)


@router.post(
    "/otp/verify",
    response_model=LoginResponse,
    dependencies=[Depends(rate_limiter(limit=5, window_seconds=60))],
)
async def verify_otp(
    request: Request,
    payload: VerifyOTPRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> LoginResponse:
    return await auth_service.verify_otp(
        payload=payload,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


# ---------------------------------------------------------
# Password Recovery
# ---------------------------------------------------------
@router.post(
    "/password/forgot",
    dependencies=[Depends(rate_limiter(limit=3, window_seconds=60))],
)
async def forgot_password(
    payload: ForgotPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return await auth_service.forgot_password(payload)


@router.post(
    "/password/reset",
    dependencies=[Depends(rate_limiter(limit=3, window_seconds=60))],
)
async def reset_password(
    payload: ResetPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return await auth_service.reset_password(payload)


# ---------------------------------------------------------
# Refresh & Session Management
# ---------------------------------------------------------
@router.post("/refresh", response_model=LoginResponse)
async def refresh_access_token(
    payload: AccessTokenRefreshRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
) -> LoginResponse:
    return await auth_service.refresh(
        refresh_token=payload.refresh_token,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    request: Request,
    payload: AccessTokenRefreshRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
) -> LogoutResponse:
    await auth_service.logout(current_user=current_user, refresh_token=payload.refresh_token)
    token_id = getattr(request.state, "token_id", None)
    token_expiry = getattr(request.state, "token_expires_at", None)
    if token_id is not None and token_expiry is not None:
        from datetime import UTC, datetime

        expires_at = datetime.fromtimestamp(token_expiry, tz=UTC)
        await auth_service.revoke_access_token(token_id=token_id, expires_at=expires_at)
    return LogoutResponse(message="Logged out successfully.")


@router.get("/me", response_model=AuthenticatedUser)
async def read_current_user(
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> AuthenticatedUser:
    return current_user
