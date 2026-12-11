import logging
from pathlib import Path
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routers.base import api_router
from app.core.config import settings
from app.database.session import engine
from app.exceptions.register_handlers import register_exception_handlers
from app.middleware.request_logging import log_requests
from app.scripts.create_admin import create_admin
from app.utils.logging_config import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown resources.

    This context runs initialization before serving requests and cleanup on exit.
    """
    configure_logging()
    logger = logging.getLogger("app")
    admin_created = await create_admin()
    logger.info("Admin seed: %s", admin_created)
    logger.info("Application started")

    try:
        yield
    finally:
        await engine.dispose()
        logger.info("Application stopped")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "A role-based error ticket management API for reporting, tracking, and "
        "resolving issues. It supports attachments, remarks, status history, "
        "and user administration for administrators and employees."
    ),
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
upload_dir = Path(settings.UPLOAD_DIR)
upload_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")
app.middleware("http")(log_requests)
register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_PREFIX)


