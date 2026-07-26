"""
User Endpoints

- POST /api/v1/users — Create or identify a user by email
- GET /api/v1/users/{user_id}/usage — Get usage statistics
"""

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.user import CreateUserRequest, UsageStatsResponse, UserResponse
from app.services.user_service import UserService
from app.utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Users"])

user_service = UserService()


@router.post("/users", response_model=UserResponse)
async def create_user(
    request: CreateUserRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new user or return an existing one identified by email.

    This is a simple email-based identification system.
    No password or authentication is required for the MVP.

    Args:
        request: User creation request with email.
        db: Database session (injected).

    Returns:
        UserResponse with user details.
    """
    user = await user_service.get_or_create_user(db, request.email)

    logger.info("User identified", extra={"user_id": user.id, "email": user.email})

    return UserResponse(
        id=user.id,
        email=user.email,
        status=user.status,
        created_at=user.created_at,
    )


@router.get("/users/{user_id}/usage", response_model=UsageStatsResponse)
async def get_user_usage(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get usage statistics for a user.

    Returns the current billing period's conversion count, limit, and remaining.

    Args:
        user_id: The user's UUID.
        db: Database session (injected).

    Returns:
        UsageStatsResponse with usage details.

    Raises:
        NotFoundError: If the user is not found.
    """
    user = await user_service.get_user_by_id(db, user_id)
    total, limit, period_start, period_end = await user_service.get_current_usage(
        db, user_id
    )
    plan_name = await user_service.get_user_plan_name(db, user_id)

    remaining = max(0, limit - total)

    logger.debug(
        "Usage stats retrieved",
        extra={
            "user_id": user_id,
            "total": total,
            "limit": limit,
            "remaining": remaining,
        },
    )

    return UsageStatsResponse(
        user_id=user.id,
        email=user.email,
        plan_name=plan_name,
        total_conversions=total,
        limit=limit,
        remaining=remaining,
        period_start=period_start,
        period_end=period_end,
    )
