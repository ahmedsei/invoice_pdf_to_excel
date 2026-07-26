"""
Payment Endpoints

- POST /api/v1/payments/create-checkout — Create a Stripe checkout session
- POST /api/v1/payments/webhook — Handle Stripe webhook events
"""

import logging

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.payment import (
    CreateCheckoutRequest,
    CreateCheckoutResponse,
    WebhookResponse,
)
from app.services.payment_service import PaymentService
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Payments"])

payment_service = PaymentService()


@router.post("/payments/create-checkout", response_model=CreateCheckoutResponse)
async def create_checkout(
    request: CreateCheckoutRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a Stripe checkout session for a subscription purchase.

    Args:
        request: Checkout creation request with user_id, price_id, and redirect URLs.
        db: Database session (injected).

    Returns:
        CreateCheckoutResponse with the Stripe checkout URL.

    Raises:
        AppException: If Stripe is not configured or the session creation fails.
    """
    checkout_url, session_id = await payment_service.create_checkout_session(
        db=db,
        user_id=request.user_id,
        price_id=request.price_id,
        success_url=request.success_url,
        cancel_url=request.cancel_url,
    )

    logger.info(
        "Checkout session created",
        extra={
            "user_id": request.user_id,
            "session_id": session_id,
        },
    )

    return CreateCheckoutResponse(
        success=True,
        checkout_url=checkout_url,
        session_id=session_id,
    )


@router.post("/payments/webhook", response_model=WebhookResponse)
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(..., alias="stripe-signature"),
    db: AsyncSession = Depends(get_db),
):
    """
    Handle incoming Stripe webhook events.

    Processes subscription lifecycle events:
    - checkout.session.completed
    - customer.subscription.updated
    - customer.subscription.deleted

    Args:
        request: The raw HTTP request (to read the body).
        stripe_signature: The Stripe signature header for verification.
        db: Database session (injected).

    Returns:
        WebhookResponse indicating the event was received.
    """
    payload = await request.body()

    event_type = await payment_service.handle_webhook(
        db=db,
        payload=payload,
        sig_header=stripe_signature,
    )

    logger.info("Webhook processed", extra={"event_type": event_type})

    return WebhookResponse(received=True)
