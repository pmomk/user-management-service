from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.dependencies import get_current_user
from app.models import APIKey
from app.schemas.api_key import APIKeyCreateRequest, APIKeyCreateResponse, APIKeyPublic
from app.utils.security import generate_api_key, sha256_hex
from app.utils.exceptions import NotFoundError, ForbiddenError
from app.services.audit_service import create_audit_log, AuditActions

router = APIRouter(prefix="/api/v1/api-keys", tags=["api-keys"])


@router.post("", response_model=APIKeyCreateResponse, status_code=201)
async def create_key(req: Request, payload: APIKeyCreateRequest, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    raw = generate_api_key()
    key = APIKey(
        key_hash=sha256_hex(raw),
        name=payload.name,
        user_id=user.id,
        scopes=payload.scopes,
        is_active=True,
        expires_at=payload.expires_at,
    )
    db.add(key)
    await db.commit()
    await db.refresh(key)

    await create_audit_log(
        db,
        user_id=user.id,
        action=AuditActions.API_KEY_CREATE,
        resource_type="api_key",
        resource_id=key.id,
        ip_address=req.client.host if req.client else "unknown",
        user_agent=req.headers.get("user-agent", ""),
        details={"name": key.name, "scopes": key.scopes},
    )

    return APIKeyCreateResponse(
        id=key.id,
        name=key.name,
        scopes=key.scopes,
        is_active=key.is_active,
        expires_at=key.expires_at,
        created_at=key.created_at,
        api_key=raw,
    )


@router.get("", response_model=list[APIKeyPublic])
async def list_keys(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(APIKey).where(APIKey.user_id == user.id).order_by(APIKey.created_at.desc()))
    return list(res.scalars().all())


@router.get("/{key_id}", response_model=APIKeyPublic)
async def get_key(key_id: uuid.UUID, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(APIKey).where(APIKey.id == key_id))
    key = res.scalar_one_or_none()
    if not key:
        raise NotFoundError(message="API key not found")
    if key.user_id != user.id and user.role.value != "ADMIN":
        raise ForbiddenError(message="Cannot access this API key")
    return key


@router.delete("/{key_id}", status_code=204)
async def delete_key(req: Request, key_id: uuid.UUID, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(APIKey).where(APIKey.id == key_id))
    key = res.scalar_one_or_none()
    if not key:
        raise NotFoundError(message="API key not found")
    if key.user_id != user.id and user.role.value != "ADMIN":
        raise ForbiddenError(message="Cannot delete this API key")

    key.is_active = False
    await db.commit()

    await create_audit_log(
        db,
        user_id=user.id,
        action=AuditActions.API_KEY_DELETE,
        resource_type="api_key",
        resource_id=key.id,
        ip_address=req.client.host if req.client else "unknown",
        user_agent=req.headers.get("user-agent", ""),
        details={},
    )
    return None