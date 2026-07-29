"""
Feature Request API Schemas

Pydantic models for the "Notify Me" feature request endpoints.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------


class CreateFeatureRequest(BaseModel):
    """Request to be notified when a specific feature is available."""

    email: str = Field(
        ...,
        description="User email address to send notification to",
        examples=["user@example.com"],
    )
    feature_key: str = Field(
        ...,
        description="Unique identifier for the feature",
        examples=["receipts", "bank_statements"],
    )
    feature_name: str = Field(
        ...,
        description="Human-readable feature name",
        examples=["Receipts", "Bank Statements"],
    )


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------


class FeatureRequestResponse(BaseModel):
    """Response after submitting a feature notification request."""

    id: str = Field(..., description="Unique request ID")
    email: str = Field(..., description="User email address")
    feature_key: str = Field(..., description="Feature identifier")
    feature_name: str = Field(..., description="Feature display name")
    created_at: datetime = Field(..., description="When the request was submitted")
    message: str = Field(
        ...,
        description="User-facing message",
    )


class FeatureRequestCount(BaseModel):
    """Count of notification requests for a specific feature."""

    feature_key: str = Field(..., description="Feature identifier")
    feature_name: str = Field(..., description="Feature display name")
    request_count: int = Field(..., description="Number of users who requested notification")
