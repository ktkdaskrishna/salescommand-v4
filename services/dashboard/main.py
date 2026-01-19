"""Dashboard Service (microservice)

Purpose
- CQRS v2 read-model APIs used by the main dashboard UI:
  - /api/v2/dashboard/*
  - /api/v2/activities/*
- CQRS sync control endpoints:
  - /api/integrations/cqrs/*

This service is query-heavy and should be horizontally scalable.

API compatibility
- Matches v3.2 monolith route structure.
"""

import logging

from fastapi import FastAPI, APIRouter

from core.app_base import create_base_app
from core.config import settings
from core.database import Database
from api.v2_dashboard import router as v2_dashboard_router
from api.v2_activities import router as v2_activities_router
from api.cqrs_sync_api import router as cqrs_sync_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = create_base_app(title="SalesCommand Dashboard Service", version="3.2")

    api_router = APIRouter(prefix="/api")
    api_router.include_router(v2_dashboard_router, prefix="/v2/dashboard")
    api_router.include_router(v2_activities_router, prefix="/v2/activities")
    api_router.include_router(cqrs_sync_router, prefix="/integrations/cqrs")

    @api_router.get("/health")
    async def health():
        return {"status": "ok", "service": "dashboard"}

    app.include_router(api_router)

    @app.on_event("startup")
    async def startup():
        await Database.connect(settings.MONGO_URL, settings.DB_NAME)
        logger.info("Dashboard service started")

    @app.on_event("shutdown")
    async def shutdown():
        await Database.disconnect()
        logger.info("Dashboard service stopped")

    return app


app = create_app()
