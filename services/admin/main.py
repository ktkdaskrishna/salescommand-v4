"""Admin Service (microservice)

Purpose
- Administrative endpoints: permissions, roles, departments, user approval flows
- Admin observability endpoints (admin logs)

API compatibility
- Endpoints remain under /api/admin/* and /api/admin-logs/*
"""

import logging

from fastapi import FastAPI, APIRouter

from core.app_base import create_base_app
from core.config import settings
from core.database import Database
from routes.admin import router as admin_router
from routes.admin_logs import router as admin_logs_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = create_base_app(title="SalesCommand Admin Service", version="3.2")

    api_router = APIRouter(prefix="/api")
    api_router.include_router(admin_router)
    api_router.include_router(admin_logs_router)

    @api_router.get("/health")
    async def health():
        return {"status": "ok", "service": "admin"}

    app.include_router(api_router)

    @app.on_event("startup")
    async def startup():
        await Database.connect(settings.MONGO_URL, settings.DB_NAME)
        logger.info("Admin service started")

    @app.on_event("shutdown")
    async def shutdown():
        await Database.disconnect()
        logger.info("Admin service stopped")

    return app


app = create_app()
