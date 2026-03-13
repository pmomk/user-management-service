from __future__ import annotations

import re
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.config import settings
from app.utils.exceptions import UnauthorizedError, ValidationError


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=settings.bcrypt_rounds,
)


PASSWORD_POLICY = re.compile(r"^(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$")


def validate_password_strength(password: str) -> None:
    if len(password.encode("utf-8")) > 72:
        raise ValidationError(
            message="Password does not meet requirements",
            details=[{"field": "password", "message": "Password must be at most 72 bytes"}],
        )
    if not PASSWORD_POLICY.match(password):
        raise ValidationError(
            message="Password does not meet strength requirements",
            details=[{"field": "password", "message": "Min 8 chars, 1 uppercase, 1 number, 1 special char"}],
        )


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def create_access_token(subject: str, extra: dict[str, Any]) -> tuple[str, int]:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": subject, "exp": expire, **extra}
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, int(settings.access_token_expire_minutes * 60)


def decode_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except JWTError as e:
        raise UnauthorizedError(message="Invalid token") from e

def generate_email_verification_token() -> str:
    return "ev_" + secrets.token_urlsafe(32)

def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def generate_api_key() -> str:
    # raw secret shown ONCE to user
    return "ak_" + secrets.token_urlsafe(48)