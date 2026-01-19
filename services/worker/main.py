"""Worker Service (bootstrap + background sync)

This service is the "always-on" companion to the API microservices.

Responsibilities
- Run one-time bootstrap for a brand new database:
  - Seed RBAC defaults (permissions/roles/departments)
  - Seed default integrations (odoo/ms365/salesforce)
  - Seed a default superadmin user
- Run the Odoo background sync scheduler (same logic as v3.2)

Why this exists
The original v3.2 monolith executed these steps inside FastAPI lifespan.
In a microservices split there is no single "main" process, so we place
bootstrap and scheduled background jobs here.

This worker has **no HTTP API**.
"""

from __future__ import annotations

import asyncio
import logging
import os
import signal

from core.config import settings
from core.database import Database
from scripts.bootstrap import bootstrap_all
from services.sync.background_sync import start_background_sync, stop_background_sync


logger = logging.getLogger(__name__)


async def _run() -> None:
    # Connect DB
    await Database.connect(settings.MONGO_URL, settings.DB_NAME)
    logger.info("Worker connected to MongoDB")

    # Seed initial data if needed
    await bootstrap_all()

    # Start background sync scheduler (Odoo → serving zone)
    interval = int(os.getenv("SYNC_INTERVAL_MINUTES", "5"))
    try:
        await start_background_sync(interval_minutes=interval)
        logger.info("Background sync scheduler started (interval=%sm)", interval)
    except Exception as e:
        logger.warning("Background sync did not start: %s", e)

    # Block forever until a shutdown signal is received
    stop_event = asyncio.Event()

    def _request_stop(*_args):
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _request_stop)
        except NotImplementedError:
            # Windows / constrained environments
            pass

    await stop_event.wait()

    # Shutdown
    try:
        await stop_background_sync()
    finally:
        await Database.disconnect()
        logger.info("Worker stopped")


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    asyncio.run(_run())


if __name__ == "__main__":
    main()
