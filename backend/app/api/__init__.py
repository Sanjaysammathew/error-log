from app.api.routers import (
    auth_router,
    history_router,
    remarks_router,
    tickets_router,
    users_router,
)

__all__ = [
    "auth_router",
    "tickets_router",
    "users_router",
    "remarks_router",
    "history_router",
]