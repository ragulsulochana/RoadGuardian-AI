import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from jose import JWTError, jwt
from passlib.context import CryptContext

from backend.app.core.config import settings

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@dataclass(slots=True)
class AccessTokenPayload:
    subject: str
    token_id: str
    organization_id: str
    roles: list[str]
    expires_at: int


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return password_context.hash(password)


def create_access_token(subject: str, organization_id: str, roles: list[str]) -> tuple[str, str, datetime]:
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    token_id = str(uuid4())
    payload = {
        "sub": subject,
        "jti": token_id,
        "org_id": organization_id,
        "roles": roles,
        "type": "access",
        "exp": expires_at,
    }
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
    return token, token_id, expires_at


def decode_access_token(token: str) -> AccessTokenPayload:
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
    if payload.get("type") != "access":
        raise JWTError("Invalid token type.")
    return AccessTokenPayload(
        subject=payload["sub"],
        token_id=payload["jti"],
        organization_id=payload["org_id"],
        roles=list(payload.get("roles", [])),
        expires_at=payload["exp"],
    )


def create_refresh_token() -> tuple[str, str]:
    raw_token = secrets.token_urlsafe(64)
    hashed_token = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    return raw_token, hashed_token
