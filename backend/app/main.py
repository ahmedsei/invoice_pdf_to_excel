"""
Invoice PDF → Excel Extractor
FastAPI Backend Application
"""

import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

# Ensure the backend directory is on the Python path
# This allows the app to be run from various working directories
_backend_dir = str(Path(__file__).resolve().parent.parent)
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException


from app.api.v1.health import router as health_router
from app.config import settings
from app.utils.exceptions import (
    AppException,
    app_exception_handler,
    http_exception_handler,
    unhandled_exception_handler,
)
from app.utils.logging import get_logger, setup_logging

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup and shutdown events."""
    # Startup
    setup_logging()
    logger.info(
        "Starting %s v%s",
        settings.APP_NAME,
        settings.APP_VERSION,
    )
    yield
    # Shutdown
    logger.info("Shutting down %s", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    description="A privacy-first SaaS application that converts invoice PDFs into structured Excel spreadsheets.",

    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------

# CORS middleware configuration
origins = [
    origin.strip()
    for origin in settings.CORS_ORIGINS.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Exception Handlers
# ---------------------------------------------------------------------------

# Handle Starlette HTTP exceptions (including 404 from unmatched routes)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)  # type: ignore[arg-type]
# Handle custom application exceptions
app.add_exception_handler(AppException, app_exception_handler)  # type: ignore[arg-type]
# Catch-all for unhandled exceptions
app.add_exception_handler(Exception, unhandled_exception_handler)

# ---------------------------------------------------------------------------
# API Routers
# ---------------------------------------------------------------------------

# API v1
app.include_router(health_router, prefix="/api/v1")

# ---------------------------------------------------------------------------
# Root Endpoint
# ---------------------------------------------------------------------------


@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "message": "Invoice PDF → Excel Extractor API",
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }
