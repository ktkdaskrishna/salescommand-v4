"""Bootstrap utilities for SalesCommand

This module exists to make a brand-new environment "just work".

What it does
- Connects/initializes RBAC (permissions, roles, departments)
- Seeds a default superadmin user (if no users exist)
- Seeds default integration registry docs (odoo/ms365/salesforce)

Why it's needed
The v3.2 monolith bootstrapped the database from `server.py` lifespan.
In a microservices runtime split there is no single "main" process,
so we run bootstrap from the `worker` container.
"""

from __future__ import annotations

import os
import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Any

from core.database import Database
from services.auth.jwt_handler import hash_password
from services.rbac.service import RBACService

logger = logging.getLogger(__name__)


def _utc_now():
    return datetime.now(timezone.utc)


async def ensure_rbac_initialized() -> None:
    """Seed default RBAC entities if missing."""
    db = Database.get_db()
    rbac = RBACService(db)
    await rbac.initialize()


async def ensure_default_integrations() -> None:
    """Ensure integration registry docs exist."""
    db = Database.get_db()
    now = _utc_now()

    defaults = [
        {"integration_type": "odoo", "enabled": False, "config": {}, "sync_status": "pending"},
        {"integration_type": "ms365", "enabled": False, "config": {}, "sync_status": "pending"},
        {"integration_type": "salesforce", "enabled": False, "config": {}, "sync_status": "pending"},
    ]

    for d in defaults:
        existing = await db.integrations.find_one({"integration_type": d["integration_type"]})
        if existing:
            continue
        doc = {
            "id": str(uuid.uuid4()),
            **d,
            "created_at": now,
            "updated_at": now,
        }
        await db.integrations.insert_one(doc)
        logger.info("Seeded integration registry: %s", d["integration_type"])


async def ensure_superadmin_user() -> Dict[str, Any]:
    """Create a default superadmin user if the DB is empty.

    Credentials are controlled via env vars so you can change them without editing code.

    Env vars
    - BOOTSTRAP_SUPERADMIN_EMAIL (default: superadmin@salescommand.com)
    - BOOTSTRAP_SUPERADMIN_PASSWORD (default: demo123)
    - BOOTSTRAP_SUPERADMIN_NAME (default: Super Admin)
    """

    db = Database.get_db()
    count = await db.users.count_documents({})
    if count > 0:
        # Return an existing superadmin if present (for logs)
        existing = await db.users.find_one({"role": "super_admin"}, {"_id": 0, "password_hash": 0})
        return existing or {"message": "users already exist"}

    email = os.getenv("BOOTSTRAP_SUPERADMIN_EMAIL", "superadmin@salescommand.com").strip().lower()
    password = os.getenv("BOOTSTRAP_SUPERADMIN_PASSWORD", "demo123")
    name = os.getenv("BOOTSTRAP_SUPERADMIN_NAME", "Super Admin")

    now = _utc_now()
    user = {
        "id": str(uuid.uuid4()),
        "email": email,
        "password_hash": hash_password(password),
        "name": name,
        "role": "super_admin",
        "department": None,
        "is_active": True,
        "is_super_admin": True,
        "created_at": now,
        "updated_at": now,
    }
    await db.users.insert_one(user)
    logger.info("Seeded bootstrap superadmin: %s", email)

    return {k: v for k, v in user.items() if k not in {"password_hash"}}


async def bootstrap_all() -> None:
    """Run all bootstrap steps in a safe order."""
    await ensure_rbac_initialized()
    await ensure_default_integrations()
    await ensure_superadmin_user()
