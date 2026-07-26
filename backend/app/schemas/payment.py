"""
Payment API Schemas

Pydantic models for Stripe payment and subscription endpoints.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------


class CreateCheckoutRequest(BaseModel):
    """Request to create a Stripe checkout session."""

    user_id: str = Field(..., description="User ID for the checkout")
    price_id: str = Field(
        ...,
        description="Stripe price ID for the selected plan",
        examples=["price_12345"],
    )
    success_url: str = Field(
        ...,
        description="URL to redirect to on successful payment",
        examples=["https://example.com/success?session_id={CHECKOUT_SESSION_ID}"],
    )
    cancel_url: str = Field(
        ...,
        description="URL to redirect to on cancelled payment",
        examples=["https://example.com/pricing"],
    )


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------


class CreateCheckoutResponse(BaseModel):
    """Response containing the Stripe checkout URL."""

    success: bool = Field(True, description="Whether the session was created")
    checkout_url: str = Field(
        ..., description="URL to redirect the user to Stripe checkout"
    )
    session_id: str = Field(..., description="Stripe checkout session ID")


class WebhookResponse(BaseModel):
    """Response from a Stripe webhook event."""

    received: bool = Field(True, description="Whether the event was received")
