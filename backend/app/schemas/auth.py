from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterCitizenRequest(BaseModel):
    organization_code: str = Field(default="city-ops", min_length=2, max_length=50)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = Field(default=None, max_length=30)
    language_code: str = Field(default="en", min_length=2, max_length=10)


class RegisterEngineerRequest(BaseModel):
    organization_code: str = Field(default="city-ops", min_length=2, max_length=50)
    department_id: UUID | None = None
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = Field(default=None, max_length=30)
    badge_number: str | None = Field(default=None, max_length=50)


class RegisterAdminRequest(BaseModel):
    organization_code: str = Field(default="city-ops", min_length=2, max_length=50)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = Field(default=None, max_length=30)


class CitizenLoginRequest(BaseModel):
    identifier: str = Field(description="Email or Phone Number")
    password: str = Field(min_length=6)


class EngineerLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class SendOTPRequest(BaseModel):
    phone_or_email: str = Field(min_length=5, max_length=255)


class VerifyOTPRequest(BaseModel):
    phone_or_email: str = Field(min_length=5, max_length=255)
    otp_code: str = Field(min_length=6, max_length=6)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=16)
    new_password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=16)


class AccessTokenRefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=32)


class AuthenticatedUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    first_name: str
    last_name: str
    email: EmailStr | None
    phone: str | None
    roles: list[str]
    user_type: str
    status: str
    verification_status: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_at: datetime
    user: AuthenticatedUser


class LogoutResponse(BaseModel):
    message: str


class UserSessionResponse(BaseModel):
    session_id: UUID
    user_agent: str | None = None
    ip_address: str | None = None
    created_at: datetime
    expires_at: datetime
    is_active: bool
