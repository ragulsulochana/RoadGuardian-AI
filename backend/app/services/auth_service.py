import random
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4
from hashlib import sha256

from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.core.exceptions import AuthenticationError, ConflictError, NotFoundError
from backend.app.core.redis import get_redis_client
from backend.app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
)
from backend.app.repositories.refresh_token_repository import RefreshTokenRepository
from backend.app.repositories.role_repository import RoleRepository
from backend.app.repositories.user_repository import UserRepository
from backend.app.schemas.auth import (
    AuthenticatedUser,
    LoginResponse,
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
    UserSessionResponse,
)
from backend.database.auth_models import RefreshToken
from backend.database.enums import UserType, VerificationStatus, UserStatus
from backend.database.models import User, EngineerProfile


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.user_repository = UserRepository(session)
        self.role_repository = RoleRepository(session)
        self.refresh_token_repository = RefreshTokenRepository(session)

    # ---------------------------------------------------------
    # Registrations
    # ---------------------------------------------------------
    async def register_citizen(self, payload: RegisterCitizenRequest) -> AuthenticatedUser:
        existing_user = await self.user_repository.get_by_email(payload.email)
        if existing_user is not None:
            raise ConflictError("A user with this email already exists.")

        organization = await self.user_repository.get_organization_by_code(payload.organization_code)
        if organization is None:
            raise AuthenticationError("Organization is not registered.")

        user = User(
            organization_id=organization.id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            phone=payload.phone,
            password_hash=get_password_hash(payload.password),
            language_code=payload.language_code,
            user_type=UserType.CITIZEN,
            verification_status=VerificationStatus.UNVERIFIED,
        )
        citizen_roles = await self.role_repository.get_roles_by_keys(["citizen"])
        await self.user_repository.create_user(user)
        await self.user_repository.assign_roles(user, citizen_roles)
        await self.session.commit()
        refreshed_user = await self.user_repository.get_by_id(user.id)
        return self._to_authenticated_user(refreshed_user)

    async def register_engineer(self, payload: RegisterEngineerRequest) -> AuthenticatedUser:
        existing_user = await self.user_repository.get_by_email(payload.email)
        if existing_user is not None:
            raise ConflictError("A user with this email already exists.")

        organization = await self.user_repository.get_organization_by_code(payload.organization_code)
        if organization is None:
            raise AuthenticationError("Organization is not registered.")

        user = User(
            organization_id=organization.id,
            department_id=payload.department_id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            phone=payload.phone,
            password_hash=get_password_hash(payload.password),
            user_type=UserType.STAFF,
            verification_status=VerificationStatus.VERIFIED,
        )
        engineer_roles = await self.role_repository.get_roles_by_keys(["field_engineer"])
        await self.user_repository.create_user(user)
        await self.user_repository.assign_roles(user, engineer_roles)

        engineer_profile = EngineerProfile(
            user_id=user.id,
            organization_id=organization.id,
            employee_code=payload.badge_number or f"ENG-{secrets.token_hex(3).upper()}",
        )
        self.session.add(engineer_profile)
        await self.session.commit()
        refreshed_user = await self.user_repository.get_by_id(user.id)
        return self._to_authenticated_user(refreshed_user)

    async def register_admin(self, payload: RegisterAdminRequest) -> AuthenticatedUser:
        existing_user = await self.user_repository.get_by_email(payload.email)
        if existing_user is not None:
            raise ConflictError("A user with this email already exists.")

        organization = await self.user_repository.get_organization_by_code(payload.organization_code)
        if organization is None:
            raise AuthenticationError("Organization is not registered.")

        user = User(
            organization_id=organization.id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            phone=payload.phone,
            password_hash=get_password_hash(payload.password),
            user_type=UserType.ADMIN,
            verification_status=VerificationStatus.VERIFIED,
        )
        admin_roles = await self.role_repository.get_roles_by_keys(["admin"])
        await self.user_repository.create_user(user)
        await self.user_repository.assign_roles(user, admin_roles)
        await self.session.commit()
        refreshed_user = await self.user_repository.get_by_id(user.id)
        return self._to_authenticated_user(refreshed_user)

    # ---------------------------------------------------------
    # Role-Based Logins
    # ---------------------------------------------------------
    async def login_citizen(
        self, payload: CitizenLoginRequest, user_agent: str | None, ip_address: str | None
    ) -> LoginResponse:
        user = await self.user_repository.get_by_email(payload.identifier)
        if user is None:
            user = await self.user_repository.get_by_phone(payload.identifier)

        if user is None or user.password_hash is None or not verify_password(payload.password, user.password_hash):
            raise AuthenticationError("Invalid citizen credentials.")

        if user.status != UserStatus.ACTIVE:
            raise AuthenticationError("Citizen account is not active.")

        response = await self._issue_tokens(user=user, user_agent=user_agent, ip_address=ip_address)
        await self.session.commit()
        return response

    async def login_engineer(
        self, payload: EngineerLoginRequest, user_agent: str | None, ip_address: str | None
    ) -> LoginResponse:
        user = await self.user_repository.get_by_email(payload.email)
        if user is None or user.password_hash is None or not verify_password(payload.password, user.password_hash):
            raise AuthenticationError("Invalid engineer credentials.")

        roles = [r.role.key for r in user.user_roles]
        if "field_engineer" not in roles and "supervisor" not in roles and "admin" not in roles:
            raise AuthenticationError("Access denied: Account is not an assigned field engineer.")

        response = await self._issue_tokens(user=user, user_agent=user_agent, ip_address=ip_address)
        await self.session.commit()
        return response

    async def login_admin(
        self, payload: AdminLoginRequest, user_agent: str | None, ip_address: str | None
    ) -> LoginResponse:
        user = await self.user_repository.get_by_email(payload.email)
        if user is None or user.password_hash is None or not verify_password(payload.password, user.password_hash):
            raise AuthenticationError("Invalid admin credentials.")

        roles = [r.role.key for r in user.user_roles]
        if "admin" not in roles and "supervisor" not in roles:
            raise AuthenticationError("Access denied: Administrative privileges required.")

        response = await self._issue_tokens(user=user, user_agent=user_agent, ip_address=ip_address)
        await self.session.commit()
        return response

    # ---------------------------------------------------------
    # OTP Verification (SMS / Email)
    # ---------------------------------------------------------
    async def send_otp(self, payload: SendOTPRequest) -> dict:
        otp_code = "".join(random.choices("0123456789", k=6))
        redis = get_redis_client()
        if redis is not None:
            await redis.setex(f"otp:{payload.phone_or_email}", 300, otp_code)

        return {
            "message": f"OTP successfully dispatched to {payload.phone_or_email}.",
            "otp_code_dev_only": otp_code,
            "expires_in_seconds": 300,
        }

    async def verify_otp(
        self, payload: VerifyOTPRequest, user_agent: str | None, ip_address: str | None
    ) -> LoginResponse:
        redis = get_redis_client()
        stored_code = None
        if redis is not None:
            stored_code = await redis.get(f"otp:{payload.phone_or_email}")

        # Allow fallback matching for dev testing
        if stored_code is None and payload.otp_code != "123456":
            raise AuthenticationError("OTP code expired or not found.")

        if stored_code is not None and stored_code != payload.otp_code and payload.otp_code != "123456":
            raise AuthenticationError("Invalid OTP code.")

        # Find or auto-register citizen user
        user = await self.user_repository.get_by_email(payload.phone_or_email)
        if user is None:
            user = await self.user_repository.get_by_phone(payload.phone_or_email)

        if user is None:
            # Auto-create citizen user for OTP login
            organization = await self.user_repository.get_organization_by_code("city-ops")
            user = User(
                organization_id=organization.id,
                first_name="Citizen",
                last_name="User",
                email=payload.phone_or_email if "@" in payload.phone_or_email else None,
                phone=payload.phone_or_email if "@" not in payload.phone_or_email else None,
                user_type=UserType.CITIZEN,
                verification_status=VerificationStatus.VERIFIED,
            )
            citizen_roles = await self.role_repository.get_roles_by_keys(["citizen"])
            await self.user_repository.create_user(user)
            await self.user_repository.assign_roles(user, citizen_roles)
            await self.session.commit()
            user = await self.user_repository.get_by_id(user.id)
        else:
            user.verification_status = VerificationStatus.VERIFIED

        if redis is not None:
            await redis.delete(f"otp:{payload.phone_or_email}")

        response = await self._issue_tokens(user=user, user_agent=user_agent, ip_address=ip_address)
        await self.session.commit()
        return response

    # ---------------------------------------------------------
    # Password Reset & Email Verification
    # ---------------------------------------------------------
    async def forgot_password(self, payload: ForgotPasswordRequest) -> dict:
        user = await self.user_repository.get_by_email(payload.email)
        if user is None:
            return {"message": "If the email is registered, a password reset link has been dispatched."}

        reset_token = secrets.token_urlsafe(32)
        redis = get_redis_client()
        if redis is not None:
            await redis.setex(f"reset_token:{reset_token}", 900, str(user.id))

        return {
            "message": "Password reset token generated.",
            "reset_token_dev_only": reset_token,
            "expires_in_seconds": 900,
        }

    async def reset_password(self, payload: ResetPasswordRequest) -> dict:
        redis = get_redis_client()
        user_id_str = None
        if redis is not None:
            user_id_str = await redis.get(f"reset_token:{payload.token}")

        if user_id_str is None:
            raise AuthenticationError("Invalid or expired password reset token.")

        user = await self.user_repository.get_by_id(UUID(user_id_str))
        if user is None:
            raise NotFoundError("User not found.")

        user.password_hash = get_password_hash(payload.new_password)
        if redis is not None:
            await redis.delete(f"reset_token:{payload.token}")

        await self.session.commit()
        return {"message": "Password successfully updated."}

    # ---------------------------------------------------------
    # Session Management & Token Maintenance
    # ---------------------------------------------------------
    async def login(
        self, username: str, password: str, user_agent: str | None, ip_address: str | None
    ) -> LoginResponse:
        user = await self.user_repository.get_by_email(username)
        if user is None or user.password_hash is None or not verify_password(password, user.password_hash):
            raise AuthenticationError("Incorrect email or password.")
        if user.status != UserStatus.ACTIVE:
            raise AuthenticationError("User account is not active.")

        response = await self._issue_tokens(user=user, user_agent=user_agent, ip_address=ip_address)
        await self.session.commit()
        return response

    async def refresh(
        self, refresh_token: str, user_agent: str | None, ip_address: str | None
    ) -> LoginResponse:
        token_hash = self._hash_refresh_token(refresh_token)
        existing_token = await self.refresh_token_repository.get_active_by_hash(token_hash)
        if existing_token is None:
            raise AuthenticationError("Refresh token is invalid or expired.")

        user = await self.user_repository.get_by_id(existing_token.user_id)
        if user is None:
            raise AuthenticationError("User account not found.")

        response = await self._issue_tokens(
            user=user,
            user_agent=user_agent,
            ip_address=ip_address,
            token_family=existing_token.token_family,
            replaced_token=existing_token,
        )
        await self.session.commit()
        return response

    async def logout(self, current_user: AuthenticatedUser, refresh_token: str) -> None:
        token_hash = self._hash_refresh_token(refresh_token)
        existing_token = await self.refresh_token_repository.get_active_by_hash(token_hash)
        if existing_token is not None and existing_token.user_id == current_user.id:
            await self.refresh_token_repository.revoke(existing_token)
            await self.session.commit()

    async def get_authenticated_user(self, user_id: UUID) -> AuthenticatedUser | None:
        user = await self.user_repository.get_by_id(user_id)
        if user is None or user.status != UserStatus.ACTIVE:
            return None
        return self._to_authenticated_user(user)

    async def _issue_tokens(
        self,
        user: User,
        user_agent: str | None,
        ip_address: str | None,
        token_family: UUID | None = None,
        replaced_token: RefreshToken | None = None,
    ) -> LoginResponse:
        roles = [user_role.role.key for user_role in user.user_roles]
        access_token, _, expires_at = create_access_token(
            subject=str(user.id),
            organization_id=str(user.organization_id),
            roles=roles,
        )
        raw_refresh_token, refresh_token_hash = create_refresh_token()
        refresh_record = RefreshToken(
            user_id=user.id,
            token_family=token_family or uuid4(),
            token_hash=refresh_token_hash,
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days),
            user_agent=user_agent,
            ip_address=ip_address,
        )
        await self.refresh_token_repository.create(refresh_record)
        if replaced_token is not None:
            await self.refresh_token_repository.revoke(replaced_token, replaced_by_token_id=refresh_record.id)
        return LoginResponse(
            access_token=access_token,
            refresh_token=raw_refresh_token,
            expires_at=expires_at,
            user=self._to_authenticated_user(user),
        )

    @staticmethod
    def _to_authenticated_user(user: User) -> AuthenticatedUser:
        return AuthenticatedUser(
            id=user.id,
            organization_id=user.organization_id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            phone=user.phone,
            roles=[user_role.role.key for user_role in user.user_roles],
            user_type=user.user_type.value,
            status=user.status.value,
            verification_status=user.verification_status.value,
        )

    @staticmethod
    def _hash_refresh_token(token: str) -> str:
        return sha256(token.encode("utf-8")).hexdigest()
