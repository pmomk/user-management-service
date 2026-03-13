from __future__ import annotations

from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import User, RefreshToken
from app.schemas.auth import RegisterRequest
from app.utils.security import (
    hash_password,
    verify_password,
    validate_password_strength,
    create_access_token,
    generate_refresh_token,
    sha256_hex,
)
from app.utils.exceptions import ConflictError, UnauthorizedError, ForbiddenError
from app.utils.security import generate_email_verification_token

from app.config import settings
from app.utils.security import generate_email_verification_token


async def register_user(db: AsyncSession, payload: RegisterRequest) -> tuple[User, str]:
    validate_password_strength(payload.password)

    existing = await db.execute(
        select(User).where((User.email == payload.email) | (User.username == payload.username))
    )
    if existing.scalar_one_or_none():
        raise ConflictError(message="Email or username already exists")

    # 1) Create user first
    user = User(
        email=payload.email,
        username=payload.username,
        password_hash=hash_password(payload.password),
        first_name=payload.first_name,
        last_name=payload.last_name,
        role="USER",
        is_active=True,
        is_verified=False,
    )

    # 2) Then create verification token and attach to user
    raw_token = generate_email_verification_token()
    user.verification_token_hash = sha256_hex(raw_token)
    user.verification_token_expires_at = datetime.now(timezone.utc) + timedelta(hours=24)

    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user, raw_token


async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
    res = await db.execute(select(User).where(User.email == email))
    user = res.scalar_one_or_none()
    if not user or not verify_password(password, user.password_hash):
        raise UnauthorizedError(message="Invalid credentials")

    if not user.is_active:
        raise ForbiddenError(message="User is inactive")
    if not user.is_verified:
        raise ForbiddenError(message="Email not verified")

    return user


async def issue_tokens(db: AsyncSession, user: User) -> tuple[str, str, int]:
    access, expires_in = create_access_token(str(user.id), {"role": user.role.value})
    raw_refresh = generate_refresh_token()
    refresh_hash = sha256_hex(raw_refresh)

    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)

    rt = RefreshToken(
        user_id=user.id,
        token_hash=refresh_hash,
        is_revoked=False,
        expires_at=expires_at,
    )
    db.add(rt)
    await db.commit()
    return access, raw_refresh, expires_in

async def verify_email_token(db: AsyncSession, token: str) -> None:
    token_hash = sha256_hex(token)
    res = await db.execute(select(User).where(User.verification_token_hash == token_hash))
    user = res.scalar_one_or_none()
    if not user:
        raise UnauthorizedError(message="Invalid verification token")

    if not user.verification_token_expires_at or user.verification_token_expires_at <= datetime.now(timezone.utc):
        raise UnauthorizedError(message="Verification token expired")

    user.is_verified = True
    user.verification_token_hash = None
    user.verification_token_expires_at = None
    await db.commit()    


async def rotate_refresh_token(db: AsyncSession, refresh_token: str) -> tuple[str, str, int]:
    token_hash = sha256_hex(refresh_token)

    res = await db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    rt = res.scalar_one_or_none()
    if not rt or rt.is_revoked:
        raise UnauthorizedError(message="Invalid refresh token")

    if rt.expires_at <= datetime.now(timezone.utc):
        raise UnauthorizedError(message="Refresh token expired")

    # revoke old
    rt.is_revoked = True
    await db.commit()

    # new pair
    user_res = await db.execute(select(User).where(User.id == rt.user_id))
    user = user_res.scalar_one()
    return await issue_tokens(db, user)


async def revoke_refresh_token(db: AsyncSession, refresh_token: str) -> None:
    token_hash = sha256_hex(refresh_token)
    res = await db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    rt = res.scalar_one_or_none()
    if rt:
        rt.is_revoked = True
        await db.commit()


async def change_password(db: AsyncSession, user: User, old_password: str, new_password: str) -> None:
    if not verify_password(old_password, user.password_hash):
        raise UnauthorizedError(message="Old password incorrect")
    validate_password_strength(new_password)
    user.password_hash = hash_password(new_password)
    await db.commit()