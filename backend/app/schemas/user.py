"""
User API Schemas

Pydantic models for user management endpoints.
"""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------


class CreateUserRequest(BaseModel):
    """Request to create or identify a user by email."""

    email: str = Field(
        ...,
        description="User email address",
        examples=["user@example.com"],
    )


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------


class UserResponse(BaseModel):
    """User information returned by the API."""

    id: str = Field(..., description="Unique user ID")
    email: str = Field(..., description="User email address")
    status: str = Field(..., description="Account status (active, suspended)")
    created_at: datetime = Field(..., description="Account creation timestamp")


class UsageStatsResponse(BaseModel):
    """Usage statistics for a user."""

    user_id: str = Field(..., description="Unique user ID")
    email: str = Field(..., description="User email address")
    plan_name: str = Field(..., description="Current subscription plan")
    total_conversions: int = Field(..., description="Total conversions this period")
    limit: int = Field(..., description="Conversion limit for this period")
    remaining: int = Field(..., description="Remaining conversions this period")
    period_start: date = Field(..., description="Start of current billing period")
    period_end: date = Field(..., description="End of current billing period")
