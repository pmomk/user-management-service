from __future__ import annotations

import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.config import settings
from app.utils.logging import configure_logging, logger
from app.utils.exceptions import AppError
from app.schemas.common import HealthResponse

from app.rate_limit import limiter
from app.routers import auth_router, users_router, orgs_router, admin_router
from app.routers.api_keys import router as api_keys_router
from app.routers import service_router
from app.routers import auth_router, users_router, orgs_router, admin_router, api_keys_router, service_router
from sqlalchemy.orm import selectinload


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title=settings.app_name)

    # SlowAPI
    app.state.limiter = limiter
    app.add_middleware(SlowAPIMiddleware)

    # CORS
    origins = settings.cors_origin_list()
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response

    @app.middleware("http")
    async def security_headers_middleware(request: Request, call_next):
        response = await call_next(request)
        if settings.security_headers_enabled:
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Referrer-Policy"] = "no-referrer"
            response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none';"
        return response

    # Exception handlers (consistent error format)
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        logger.info(
            "app_error",
            request_id=getattr(request.state, "request_id", None),
            code=exc.code,
            message=exc.message,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}},
        )

    @app.exception_handler(RateLimitExceeded)
    async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
        return JSONResponse(
            status_code=429,
            content={"error": {"code": "RATE_LIMITED", "message": "Too many requests", "details": []}},
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception):
        logger.error(
            "unhandled_exception",
            request_id=getattr(request.state, "request_id", None),
            error=str(exc),
        )
        return JSONResponse(
            status_code=500,
            content={"error": {"code": "INTERNAL_ERROR", "message": "Internal server error", "details": []}},
        )

    # Routers (ALL includes inside create_app)
    app.include_router(auth_router)
    app.include_router(users_router)
    app.include_router(orgs_router)
    app.include_router(admin_router)
    app.include_router(api_keys_router)
    app.include_router(service_router)

    @app.get("/health", response_model=HealthResponse)
    async def health():
        return HealthResponse(status="ok", service=settings.app_name, extra={"env": settings.environment})

    return app


app = create_app()