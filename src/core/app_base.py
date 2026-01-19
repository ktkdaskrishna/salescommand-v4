"""Shared FastAPI application factory.

Production goals
- Consistent middleware (CORS, error/session logging)
- Consistent exception handling

Each microservice imports this factory and then mounts its own routers.
"""

import logging

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from core.config import settings
from middleware.error_handler import (
    error_handler_middleware,
    http_exception_handler,
    validation_exception_handler,
)

logger = logging.getLogger(__name__)


def create_base_app(*, title: str, version: str) -> FastAPI:
    app = FastAPI(title=title, version=version)

    # CORS
    allow_origins = settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS != "*" else ["*"]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Error/session logging
    app.add_middleware(BaseHTTPMiddleware, dispatch=error_handler_middleware)

    # Exception handlers
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)

    return app
