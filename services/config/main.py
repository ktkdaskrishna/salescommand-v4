"""Config Service (microservice)

Purpose
- Role configuration (widget registry, navigation items)
- Sales process configuration (service lines, pipeline stages)
- Blue Sheet configuration (weights)
- Targets, role targets, progress reports
- User dashboard layout configuration

API compatibility
- Endpoints remain under /api/config/*
"""

import logging

from fastapi import FastAPI, APIRouter

from core.app_base import create_base_app
from core.config import settings
from core.database import Database
from routes.config import router as config_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = create_base_app(title="SalesCommand Config Service", version="3.2")

    api_router = APIRouter(prefix="/api")
    api_router.include_router(config_router)

    @api_router.get("/health")
    async def health():
        return {"status": "ok", "service": "config"}

    app.include_router(api_router)

    @app.on_event("startup")
    async def startup():
        await Database.connect(settings.MONGO_URL, settings.DB_NAME)
        logger.info("Config service started")

    @app.on_event("shutdown")
    async def shutdown():
        await Database.disconnect()
        logger.info("Config service stopped")

    return app


app = create_app()
