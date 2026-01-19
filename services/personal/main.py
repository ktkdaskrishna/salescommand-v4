"""Personal Service (microservice)

Purpose
- Per-user Microsoft 365 data (emails, calendar)
- Connection status for MS365

API compatibility
- Endpoints remain under /api/my/*
"""

import logging

from fastapi import FastAPI, APIRouter

from core.app_base import create_base_app
from core.config import settings
from core.database import Database
from routes.personal import router as personal_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = create_base_app(title="SalesCommand Personal Service", version="3.2")

    api_router = APIRouter(prefix="/api")
    api_router.include_router(personal_router)

    @api_router.get("/health")
    async def health():
        return {"status": "ok", "service": "personal"}

    app.include_router(api_router)

    @app.on_event("startup")
    async def startup():
        await Database.connect(settings.MONGO_URL, settings.DB_NAME)
        logger.info("Personal service started")

    @app.on_event("shutdown")
    async def shutdown():
        await Database.disconnect()
        logger.info("Personal service stopped")

    return app


app = create_app()
