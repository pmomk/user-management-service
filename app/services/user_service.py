from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import User, Organization
from app.utils.exceptions import NotFoundError, ForbiddenError, ConflictError


async def get_user_by_id(db: AsyncSession, user_id):
    res = await db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise NotFoundError(message="User not found")
    return user


async def update_user_me(db: AsyncSession, user: User, first_name: str, last_name: str) -> User:
    user.first_name = first_name
    user.last_name = last_name
    await db.commit()
    await db.refresh(user)
    return user


async def delete_user_me(db: AsyncSession, user: User) -> None:
    await db.delete(user)
    await db.commit()


async def list_users_scoped(db: AsyncSession, actor: User) -> list[User]:
    if actor.role.value == "ADMIN":
        res = await db.execute(select(User))
        return list(res.scalars().all())

    if actor.role.value == "MANAGER":
        res = await db.execute(select(User).where(User.organization_id == actor.organization_id))
        return list(res.scalars().all())

    raise ForbiddenError(message="Insufficient permissions")


async def update_user_scoped(db: AsyncSession, actor: User, target: User, updates: dict) -> User:
    if actor.role.value == "MANAGER":
        if target.organization_id != actor.organization_id:
            raise ForbiddenError(message="Managers can only update users in their organization")
        # Managers cannot change role to ADMIN
        if "role" in updates and updates["role"] == "ADMIN":
            raise ForbiddenError(message="Managers cannot assign ADMIN role")

    if actor.role.value not in ("ADMIN", "MANAGER"):
        raise ForbiddenError(message="Insufficient permissions")

    for k, v in updates.items():
        setattr(target, k, v)

    await db.commit()
    await db.refresh(target)
    return target


async def delete_user_admin_only(db: AsyncSession, actor: User, target: User) -> None:
    if actor.role.value != "ADMIN":
        raise ForbiddenError(message="Admin only")
    await db.delete(target)
    await db.commit()


async def ensure_org_capacity(db: AsyncSession, org_id) -> None:
    if not org_id:
        return
    org_res = await db.execute(select(Organization).where(Organization.id == org_id))
    org = org_res.scalar_one_or_none()
    if not org or not org.is_active:
        raise ConflictError(message="Organization not found or inactive")
    users_res = await db.execute(select(User).where(User.organization_id == org_id))
    count = len(list(users_res.scalars().all()))
    if count >= org.max_users:
        raise ConflictError(message="Organization user limit reached")