"""Identity Service (microservice)

Purpose
- Authentication (email/password)
- Microsoft SSO completion (approval-gated)
- Token refresh
- /auth/me

API compatibility
- All endpoints are served under /api/* exactly like the v3.2 monolith.

Notes
- This service shares the same MongoDB database and JWT settings as the other services.
- In production you would typically split databases and use an auth provider (Keycloak, Auth0, Entra ID),
  but this keeps parity with the current codebase.
"""

import logging

from fastapi import FastAPI, APIRouter

from core.app_base import create_base_app
from core.config import settings
from core.database import Database
from routes.auth import router as auth_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = create_base_app(title="SalesCommand Identity Service", version="3.2")

    api_router = APIRouter(prefix="/api")
    api_router.include_router(auth_router)

    @api_router.get("/health")
    async def health():
        return {"status": "ok", "service": "identity"}

    app.include_router(api_router)

    @app.on_event("startup")
    async def startup():
        await Database.connect(settings.MONGO_URL, settings.DB_NAME)
        logger.info("Identity service started")

    @app.on_event("shutdown")
    async def shutdown():
        await Database.disconnect()
        logger.info("Identity service stopped")

    return app


app = create_app()
