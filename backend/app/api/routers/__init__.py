from app.api.routers.auth import router as auth_router
from app.api.routers.history import router as history_router
from app.api.routers.remarks import router as remarks_router
from app.api.routers.tickets import router as tickets_router
from app.api.routers.users import router as users_router

__all__ = [
    "auth_router",
    "users_router",
    "tickets_router",
    "remarks_router",
    "history_router",
]