from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.dependencies import require_role
from app.models import User, Organization, AuditLog
from app.schemas.user import UserPublic
from app.schemas.organization import OrganizationPublic

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/users", response_model=list[UserPublic])
async def admin_users(actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(User))
    return list(res.scalars().all())


@router.get("/organizations", response_model=list[OrganizationPublic])
async def admin_orgs(actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Organization))
    return list(res.scalars().all())


@router.get("/audit-logs")
async def admin_audit_logs(actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(200))
    logs = list(res.scalars().all())
    return [
        {
            "id": str(l.id),
            "user_id": str(l.user_id) if l.user_id else None,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": str(l.resource_id) if l.resource_id else None,
            "ip_address": l.ip_address,
            "user_agent": l.user_agent,
            "details": l.details,
            "timestamp": l.timestamp.isoformat(),
        }
        for l in logs
    ]


@router.get("/stats")
async def admin_stats(actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    users = await db.execute(select(func.count(User.id)))
    orgs = await db.execute(select(func.count(Organization.id)))
    audits = await db.execute(select(func.count(AuditLog.id)))
    return {
        "users": int(users.scalar() or 0),
        "organizations": int(orgs.scalar() or 0),
        "audit_logs": int(audits.scalar() or 0),
    }