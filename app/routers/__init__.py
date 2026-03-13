from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.organizations import router as orgs_router
from app.routers.admin import router as admin_router
from app.routers.api_keys import router as api_keys_router
from app.routers.service import router as service_router

__all__ = [
    "auth_router",
    "users_router",
    "orgs_router",
    "admin_router",
    "api_keys_router",
    "service_router",
]
