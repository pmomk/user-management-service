from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from app.models import AuditLog
from datetime import datetime, timezone


class AuditActions:
    USER_REGISTER = "USER_REGISTER"
    USER_LOGIN = "USER_LOGIN"
    USER_LOGOUT = "USER_LOGOUT"
    TOKEN_REFRESH = "TOKEN_REFRESH"
    PASSWORD_CHANGE = "PASSWORD_CHANGE"
    ORG_CREATE = "ORG_CREATE"
    API_KEY_CREATE = "API_KEY_CREATE"
    API_KEY_DELETE = "API_KEY_DELETE"


async def create_audit_log(
    db: AsyncSession,
    *,
    user_id,
    action: str,
    resource_type: str,
    resource_id,
    ip_address: str,
    user_agent: str,
    details: dict,
) -> None:
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=ip_address or "unknown",
        user_agent=user_agent or "unknown",
        details=details or {},
        timestamp=datetime.now(timezone.utc),
    )
    db.add(log)
    await db.commit()