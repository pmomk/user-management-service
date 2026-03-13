from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from app.dependencies import get_api_key_user

router = APIRouter(prefix="/api/v1/service", tags=["service"])


@router.get("/ping")
async def service_ping(request: Request, user=Depends(get_api_key_user)):
    # request.state will have api_key_id if you need to log it
    return {
        "ok": True,
        "message": "API key authentication successful",
        "user_id": str(user.id),
        "role": user.role.value,
    }
