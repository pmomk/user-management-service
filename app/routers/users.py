from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.schemas.user import UserPublic, UserUpdateMe, UserUpdateByAdmin
from app.services.user_service import (
    update_user_me,
    delete_user_me,
    get_user_by_id,
    list_users_scoped,
    update_user_scoped,
    delete_user_admin_only,
)

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/me", response_model=UserPublic)
async def me(user=Depends(get_current_user)):
    return user


@router.put("/me", response_model=UserPublic)
async def update_me(payload: UserUpdateMe, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    updated = await update_user_me(db, user, payload.first_name, payload.last_name)
    return updated


@router.delete("/me", status_code=204)
async def delete_me(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await delete_user_me(db, user)
    return None


@router.get("", response_model=list[UserPublic])
async def list_users(user=Depends(require_role("ADMIN", "MANAGER")), db: AsyncSession = Depends(get_db)):
    return await list_users_scoped(db, user)


@router.get("/{user_id}", response_model=UserPublic)
async def get_user(user_id: uuid.UUID, actor=Depends(require_role("ADMIN", "MANAGER")), db: AsyncSession = Depends(get_db)):
    target = await get_user_by_id(db, user_id)
    # manager org restriction handled in service on update; for view, enforce too
    if actor.role.value == "MANAGER" and target.organization_id != actor.organization_id:
        from app.utils.exceptions import ForbiddenError
        raise ForbiddenError(message="Managers can only view users in their organization")
    return target


@router.put("/{user_id}", response_model=UserPublic)
async def update_user(
    user_id: uuid.UUID,
    payload: UserUpdateByAdmin,
    actor=Depends(require_role("ADMIN", "MANAGER")),
    db: AsyncSession = Depends(get_db),
):
    target = await get_user_by_id(db, user_id)
    updates = payload.model_dump(exclude_unset=True)
    return await update_user_scoped(db, actor, target, updates)


@router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: uuid.UUID, actor=Depends(require_role("ADMIN")), db: AsyncSession = Depends(get_db)):
    target = await get_user_by_id(db, user_id)
    await delete_user_admin_only(db, actor, target)
    return None