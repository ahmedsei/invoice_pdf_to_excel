"""
Invoice PDF → Excel Extractor
FastAPI Backend Application
"""

import os
import sys
import time
from collections.abc import Awaitable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncGenerator, Callable

# Ensure the backend directory is on the Python path
# This allows the app to be run from various working directories
_backend_dir = str(Path(__file__).resolve().parent.parent)
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


from app.api.v1.health import router as health_router
from app.api.v1.extract import router as extract_router
from app.api.v1.export import router as export_router
from app.api.v1.download import router as download_router
from app.api.v1.workbook import router as workbook_router
from app.api.v1.cloud_destinations import router as cloud_destinations_router
from app.api.v1.users import router as users_router

from app.api.v1.payments import router as payments_router
from app.api.v1.feature_requests import router as feature_requests_router
from app.api.v1.auth import router as auth_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.integrations import router as integrations_router


from app.config import settings
from app.utils.exceptions import (
    AppException,
    RateLimitError,
    app_exception_handler,
    error_response,
    http_exception_handler,
    unhandled_exception_handler,
)
from app.utils.logging import get_logger, setup_logging

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Rate Limiting State
# ---------------------------------------------------------------------------

# Simple in-memory rate limiter (per-IP, sliding window)
_request_timestamps: dict[str, list[float]] = {}
_rate_limit_cleanup_interval: int = 60  # Cleanup old entries every 60 seconds
_last_cleanup_time: float = time.time()


def _check_rate_limit(request: Request) -> None:
    """
    Check if the request exceeds the rate limit.

    Uses a sliding window approach per IP address.
    Old entries are periodically cleaned up to prevent memory leaks.
    """
    global _last_cleanup_time

    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    window_seconds = 60  # 1 minute window
    max_requests = settings.RATE_LIMIT_PER_MINUTE

    # Periodic cleanup of old entries
    if now - _last_cleanup_time > _rate_limit_cleanup_interval:
        _cleanup_rate_limit_store(now, window_seconds)
        _last_cleanup_time = now

    # Get timestamps for this IP
    timestamps = _request_timestamps.get(client_ip, [])

    # Remove timestamps outside the window
    cutoff = now - window_seconds
    recent_timestamps = [ts for ts in timestamps if ts > cutoff]

    # Check limit
    if len(recent_timestamps) >= max_requests:
        raise RateLimitError()

    # Add current timestamp
    recent_timestamps.append(now)
    _request_timestamps[client_ip] = recent_timestamps


def _cleanup_rate_limit_store(now: float, window_seconds: float) -> None:
    """Remove expired entries from the rate limit store."""
    cutoff = now - window_seconds
    expired_ips = [
        ip
        for ip, timestamps in _request_timestamps.items()
        if all(ts < cutoff for ts in timestamps)
    ]
    for ip in expired_ips:
        del _request_timestamps[ip]


# ---------------------------------------------------------------------------
# Application Lifespan
# ---------------------------------------------------------------------------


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

    # Check database connectivity
    if settings.DATABASE_URL:
        logger.info("Database configured — will connect on first request")
    else:
        logger.warning(
            "No DATABASE_URL configured — running without persistence. "
            "Set DATABASE_URL in your .env file."
        )

    yield
    # Shutdown
    logger.info("Shutting down %s", settings.APP_NAME)


# ---------------------------------------------------------------------------
# FastAPI Application
# ---------------------------------------------------------------------------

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


# Rate limiting middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next: Callable[[Request], Awaitable[JSONResponse]]) -> JSONResponse:
    """Apply rate limiting to all API requests."""
    # Skip rate limiting for health check and webhook endpoints
    path = request.url.path
    if path in ("/api/v1/health", "/api/v1/payments/webhook", "/", "/docs", "/openapi.json"):
        return await call_next(request)

    try:
        _check_rate_limit(request)
    except RateLimitError as exc:
        return await app_exception_handler(request, exc)

    return await call_next(request)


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
app.include_router(extract_router, prefix="/api/v1")
app.include_router(export_router, prefix="/api/v1")
app.include_router(download_router, prefix="/api/v1")
app.include_router(workbook_router, prefix="/api/v1")
app.include_router(cloud_destinations_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")


app.include_router(payments_router, prefix="/api/v1")
app.include_router(feature_requests_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(integrations_router, prefix="/api/v1")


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
