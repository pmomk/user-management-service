
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.rate_limit import limiter
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    MessageResponse,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    VerifyEmailRequest,
)
from app.services.audit_service import AuditActions, create_audit_log
from app.services.auth_service import (
    authenticate_user,
    change_password,
    issue_tokens,
    register_user,
    revoke_refresh_token,
    rotate_refresh_token,
    verify_email_token,
)
from app.utils.logging import logger

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=MessageResponse, status_code=201)
async def register(request: Request, payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    user, raw_token = await register_user(db, payload)

    # mock email send: log token (no real email provider)
    logger.info("verification_email_mocked", user_id=str(user.id), email=user.email, token=raw_token)

    await create_audit_log(
        db,
        user_id=user.id,
        action=AuditActions.USER_REGISTER,
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else "unknown",
        user_agent=request.headers.get("user-agent", ""),
        details={"email": user.email},
    )

    return MessageResponse(message="Registration successful. Please verify your email.")


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.rate_limit_login)
async def login(request: Request, payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await authenticate_user(db, payload.email, payload.password)

    access, refresh, expires_in = await issue_tokens(db, user)
    user.last_login_at = datetime.now(timezone.utc)
    await db.commit()

    await create_audit_log(
        db,
        user_id=user.id,
        action=AuditActions.USER_LOGIN,
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else "unknown",
        user_agent=request.headers.get("user-agent", ""),
        details={},
    )

    return TokenResponse(access_token=access, refresh_token=refresh, expires_in=expires_in)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(request: Request, payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    access, new_refresh, expires_in = await rotate_refresh_token(db, payload.refresh_token)

    await create_audit_log(
        db,
        user_id=None,
        action=AuditActions.TOKEN_REFRESH,
        resource_type="auth",
        resource_id=None,
        ip_address=request.client.host if request.client else "unknown",
        user_agent=request.headers.get("user-agent", ""),
        details={},
    )

    return TokenResponse(access_token=access, refresh_token=new_refresh, expires_in=expires_in)


@router.post("/logout", response_model=MessageResponse)
async def logout(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    await revoke_refresh_token(db, payload.refresh_token)
    return MessageResponse(message="Logged out")


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(request: Request, payload: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    await verify_email_token(db, payload.token)

    await create_audit_log(
        db,
        user_id=None,
        action="EMAIL_VERIFIED",
        resource_type="user",
        resource_id=None,
        ip_address=request.client.host if request.client else "unknown",
        user_agent=request.headers.get("user-agent", ""),
        details={},
    )

    return MessageResponse(message="Email verified successfully")


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password():
    return MessageResponse(message="Forgot password mocked (email would be sent)")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password():
    return MessageResponse(message="Reset password mocked")


@router.post("/change-password", response_model=MessageResponse)
async def change_password_route(
    request: Request,
    payload: ChangePasswordRequest,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await change_password(db, user, payload.old_password, payload.new_password)

    await create_audit_log(
        db,
        user_id=user.id,
        action=AuditActions.PASSWORD_CHANGE,
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else "unknown",
        user_agent=request.headers.get("user-agent", ""),
        details={},
    )

    return MessageResponse(message="Password changed successfully")