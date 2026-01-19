"""Data Lake Service (microservice)

Purpose
- Data Lake browsing APIs (raw / canonical / serving)
- Health check

API compatibility
- Endpoints remain under /api/data-lake/*
"""

import logging

from fastapi import FastAPI, APIRouter

from core.app_base import create_base_app
from core.config import settings
from core.database import Database
from routes.data_lake import router as data_lake_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = create_base_app(title="SalesCommand Data Lake Service", version="3.2")

    api_router = APIRouter(prefix="/api")
    api_router.include_router(data_lake_router)

    @api_router.get("/health")
    async def health():
        return {"status": "ok", "service": "datalake"}

    app.include_router(api_router)

    @app.on_event("startup")
    async def startup():
        await Database.connect(settings.MONGO_URL, settings.DB_NAME)
        logger.info("Data lake service started")

    @app.on_event("shutdown")
    async def shutdown():
        await Database.disconnect()
        logger.info("Data lake service stopped")

    return app


app = create_app()
