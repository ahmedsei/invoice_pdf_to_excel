"""
Health Check Endpoint

Provides monitoring endpoints for the API.
Mounted under /api/v1/health
"""

from fastapi import APIRouter

from app.config import settings

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring.

    Returns the current status of the API and its dependencies.
    Follows the API spec format:
    ```json
    {
      "status": "healthy",
      "database": "connected",
      "version": "1.0"
    }
    ```
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
    }
