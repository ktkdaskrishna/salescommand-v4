"""Sales Service (microservice)

Purpose
- Core sales domain APIs:
  - Opportunities (CRUD, kanban, stage transitions)
  - Accounts (list/create, 360 view)
  - Activities (list/create/complete)
  - Invoices/receivables (read)
  - KPI management
  - Incentive calculator + commission templates
  - Sync status endpoints consumed by UI
- Related domain modules:
  - Goals
  - Teams
  - Portfolios
  - Initiatives

API compatibility
- The original v3.2 monolith exposed these routes at the API root (e.g. /api/opportunities, /api/accounts, /api/goals, /api/teams, ...)
"""

import logging

from fastapi import FastAPI, APIRouter

from core.app_base import create_base_app
from core.config import settings
from core.database import Database
from routes.sales import router as sales_router
from routes.goals import router as goals_router
from routes.teams import router as teams_router
from routes.portfolios import router as portfolios_router
from routes.initiatives import router as initiatives_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = create_base_app(title="SalesCommand Sales Service", version="3.2")

    api_router = APIRouter(prefix="/api")

    # NOTE: sales_router has no prefix in the original codebase;
    # it defines routes like /opportunities, /accounts, /receivables, ...
    api_router.include_router(sales_router)
    api_router.include_router(goals_router)
    api_router.include_router(teams_router)
    api_router.include_router(portfolios_router)
    api_router.include_router(initiatives_router)

    @api_router.get("/health")
    async def health():
        return {"status": "ok", "service": "sales"}

    app.include_router(api_router)

    @app.on_event("startup")
    async def startup():
        await Database.connect(settings.MONGO_URL, settings.DB_NAME)
        logger.info("Sales service started")

    @app.on_event("shutdown")
    async def shutdown():
        await Database.disconnect()
        logger.info("Sales service stopped")

    return app


app = create_app()
