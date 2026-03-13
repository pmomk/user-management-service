from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models import Organization, User
from app.schemas.organization import OrganizationCreate, OrganizationUpdate, OrganizationPublic
from app.schemas.user import UserPublic
from app.services.user_service import ensure_org_capacity
from app.services.audit_service import create_audit_log, AuditActions
from app.utils.exceptions import NotFoundError, ConflictError, ForbiddenError

router = APIRouter(prefix="/api/v1/organizations", tags=["organizations"])


@router.post("", response_model=OrganizationPublic, status_code=201)
async def create_org(req: Request, payload: OrganizationCreate, actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Organization).where((Organization.name == payload.name) | (Organization.slug == payload.slug)))
    if existing.scalar_one_or_none():
        raise ConflictError(message="Organization name/slug already exists")

    org = Organization(
        name=payload.name,
        slug=payload.slug,
        max_users=payload.max_users,
        is_active=True,
    )
    db.add(org)
    await db.commit()
    await db.refresh(org)

    await create_audit_log(
        db,
        user_id=actor.id,
        action=AuditActions.ORG_CREATE,
        resource_type="organization",
        resource_id=org.id,
        ip_address=req.client.host if req.client else "unknown",
        user_agent=req.headers.get("user-agent", ""),
        details={"name": org.name, "slug": org.slug},
    )
    return org


@router.get("/{org_id}", response_model=OrganizationPublic)
async def get_org(org_id: uuid.UUID, actor=Depends(require_role("ADMIN", "MANAGER")), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Organization).where(Organization.id == org_id))
    org = res.scalar_one_or_none()
    if not org:
        raise NotFoundError(message="Organization not found")
    if actor.role.value == "MANAGER" and actor.organization_id != org.id:
        raise ForbiddenError(message="Managers can only access their organization")
    return org


@router.put("/{org_id}", response_model=OrganizationPublic)
async def update_org(org_id: uuid.UUID, payload: OrganizationUpdate, actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Organization).where(Organization.id == org_id))
    org = res.scalar_one_or_none()
    if not org:
        raise NotFoundError(message="Organization not found")

    updates = payload.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(org, k, v)

    await db.commit()
    await db.refresh(org)
    return org


@router.delete("/{org_id}", status_code=204)
async def delete_org(org_id: uuid.UUID, actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Organization).where(Organization.id == org_id))
    org = res.scalar_one_or_none()
    if not org:
        raise NotFoundError(message="Organization not found")

    await db.delete(org)
    await db.commit()
    return None


@router.get("/{org_id}/users", response_model=list[UserPublic])
async def list_org_users(org_id: uuid.UUID, actor=Depends(require_role("ADMIN", "MANAGER")), db: AsyncSession = Depends(get_db)):
    if actor.role.value == "MANAGER" and actor.organization_id != org_id:
        raise ForbiddenError(message="Managers can only list users of their org")

    res = await db.execute(select(User).where(User.organization_id == org_id))
    return list(res.scalars().all())


@router.post("/{org_id}/users", response_model=UserPublic)
async def invite_user_to_org(org_id: uuid.UUID, user_id: uuid.UUID, actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    await ensure_org_capacity(db, org_id)

    user_res = await db.execute(select(User).where(User.id == user_id))
    user = user_res.scalar_one_or_none()
    if not user:
        raise NotFoundError(message="User not found")

    user.organization_id = org_id
    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/{org_id}/users/{user_id}", status_code=204)
async def remove_user_from_org(org_id: uuid.UUID, user_id: uuid.UUID, actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    user_res = await db.execute(select(User).where(User.id == user_id))
    user = user_res.scalar_one_or_none()
    if not user:
        raise NotFoundError(message="User not found")
    if user.organization_id != org_id:
        raise ConflictError(message="User not in this organization")
    user.organization_id = None
    await db.commit()
    return None