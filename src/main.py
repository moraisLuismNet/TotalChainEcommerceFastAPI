import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware.error_middleware import COMMON_ERROR_MIDDLEWARE, SUCCESS_MIDDLEWARE
from src.api.routes import api_router
from src.core.config import database
from src.core.config.settings import settings
from src.core.helpers.response_helper import ResponseHelper
from src.services.email_worker import email_worker
from src.services.notification_worker import notification_worker

logger = logging.getLogger("uvicorn.error")

app = FastAPI(
    title=settings.SWAGGER_TITLE,
    description=settings.SWAGGER_DESCRIPTION,
    version="1.0.0",
    docs_url="/api-docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(SUCCESS_MIDDLEWARE)
app.add_middleware(COMMON_ERROR_MIDDLEWARE)

app.include_router(api_router, prefix="/api")

_tasks: list[asyncio.Task] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        database.init_engine()
        if settings.is_mongodb:
            database.init_mongo()
    except Exception as error:  # pragma: no cover
        logger.error("DB init failed during startup: %s", error)
    if settings.EMAIL_WORKER_ENABLED:
        _tasks.append(asyncio.create_task(email_worker()))
    if settings.NOTIFICATION_WORKER_ENABLED:
        _tasks.append(asyncio.create_task(notification_worker()))
    yield
    for task in _tasks:
        task.cancel()
    await asyncio.gather(*_tasks, return_exceptions=True)
    _tasks.clear()


@app.get("/", include_in_schema=False)
async def root():
    return ResponseHelper.success(
        {"docs": "/api-docs", "health": "/health"},
        "TotalChainEcommerceFastAPI is running",
    )


@app.get("/health", include_in_schema=False)
async def health():
    return {
        "status": "healthy",
        "provider": settings.provider,
        "db": "connected",
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=True,
    )