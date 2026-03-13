from __future__ import annotations

from typing import Annotated, Optional
from fastapi import Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import User, APIKey
from app.utils.security import decode_token, sha256_hex
from app.utils.exceptions import UnauthorizedError, ForbiddenError


DbDep = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user(
    request: Request,
    db: DbDep,
    authorization: Annotated[Optional[str], Header()] = None,
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise UnauthorizedError(message="Missing bearer token")

    token = authorization.split(" ", 1)[1].strip()
    payload = decode_token(token)

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError(message="Invalid token payload")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise UnauthorizedError(message="User not found or inactive")

    request.state.user_id = str(user.id)
    request.state.role = user.role.value
    return user


def require_role(*allowed_roles: str):
    async def _inner(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role.value not in allowed_roles:
            raise ForbiddenError(message="Insufficient permissions")
        return user

    return _inner


async def get_api_key_user(
    request: Request,
    db: DbDep,
    x_api_key: Annotated[Optional[str], Header()] = None,
) -> User:
    if not x_api_key:
        raise UnauthorizedError(message="Missing X-API-Key")

    key_hash = sha256_hex(x_api_key)

    result = await db.execute(
        select(APIKey)
        .options(selectinload(APIKey.user))
        .where(APIKey.key_hash == key_hash, APIKey.is_active.is_(True))
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise UnauthorizedError(message="Invalid API key")

    if api_key.expires_at and api_key.expires_at <= datetime.now(timezone.utc):
        raise UnauthorizedError(message="API key expired")

    api_key.last_used_at = datetime.now(timezone.utc)
    await db.commit()

    request.state.user_id = str(api_key.user_id)
    request.state.api_key_id = str(api_key.id)

    return api_key.user

    request.state.user_id = str(api_key.user_id)
    request.state.api_key_id = str(api_key.id)
    return api_key.user