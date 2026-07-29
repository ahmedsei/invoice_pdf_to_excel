"""
Payment Service

Handles Stripe payment integration for DocuFin — Financial Document Processing Platform.
Includes:
- Checkout session creation
- Webhook event processing
- Subscription status management
- Payment record creation
"""

import logging
from datetime import datetime, timezone
from decimal import Decimal

import stripe
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.payment import Payment
from app.models.subscription import Subscription
from app.models.user import User
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

# Stripe price IDs mapped to plan names
# These should be set in the Stripe dashboard
STRIPE_PRICE_TO_PLAN: dict[str, str] = {
    # "price_starter": "starter",
    # "price_professional": "professional",
    # "price_business": "business",
    # "price_enterprise": "enterprise",
}


class PaymentService:
    """Service for Stripe payment processing."""

    def __init__(self):
        self._initialized = False

    def _ensure_initialized(self) -> None:
        """Initialize the Stripe client if not already done."""
        if not self._initialized:
            api_key = settings.STRIPE_SECRET_KEY
            if api_key:
                stripe.api_key = api_key
                self._initialized = True
                logger.info("Stripe client initialized")
            else:
                logger.warning("STRIPE_SECRET_KEY not configured — payments disabled")

    # ------------------------------------------------------------------
    # Checkout Session
    # ------------------------------------------------------------------

    async def create_checkout_session(
        self,
        db: AsyncSession,
        user_id: str,
        price_id: str,
        success_url: str,
        cancel_url: str,
    ) -> tuple[str, str]:
        """
        Create a Stripe checkout session for a user.

        Args:
            db: Database session.
            user_id: The user's UUID.
            price_id: Stripe price ID for the selected plan.
            success_url: Redirect URL on successful payment.
            cancel_url: Redirect URL on cancelled payment.

        Returns:
            Tuple of (checkout_url, session_id).

        Raises:
            AppException: If Stripe is not configured or the session creation fails.
        """
        self._ensure_initialized()

        if not self._initialized:
            raise AppException(
                code="PAYMENTS_DISABLED",
                message="Payment processing is not configured. Please set STRIPE_SECRET_KEY.",
                status_code=503,
            )

        try:
            # Create Stripe checkout session
            session = stripe.checkout.Session.create(
                mode="subscription",
                line_items=[{"price": price_id, "quantity": 1}],
                client_reference_id=user_id,
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={"user_id": user_id},
            )

            logger.info(
                "Created checkout session",
                extra={
                    "session_id": session.id,
                    "user_id": user_id,
                    "price_id": price_id,
                },
            )

            checkout_url = session.url or ""
            return checkout_url, session.id

        except stripe.StripeError as e:
            logger.error(
                "Stripe checkout session creation failed",
                extra={"error": str(e), "user_id": user_id},
            )
            raise AppException(
                code="PAYMENT_FAILED",
                message="Failed to create checkout session. Please try again.",
                status_code=502,
            ) from e

    # ------------------------------------------------------------------
    # Webhook Handling
    # ------------------------------------------------------------------

    async def handle_webhook(self, db: AsyncSession, payload: bytes, sig_header: str) -> str:
        """
        Process a Stripe webhook event.

        Args:
            db: Database session.
            payload: Raw request body bytes.
            sig_header: Stripe signature header value.

        Returns:
            The event type string.

        Raises:
            AppException: If the webhook signature is invalid.
        """
        self._ensure_initialized()

        if not self._initialized:
            raise AppException(
                code="PAYMENTS_DISABLED",
                message="Payment processing is not configured.",
                status_code=503,
            )

        webhook_secret = settings.STRIPE_WEBHOOK_SECRET
        if not webhook_secret:
            raise AppException(
                code="WEBHOOK_NOT_CONFIGURED",
                message="Stripe webhook secret is not configured.",
                status_code=503,
            )

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )
        except stripe.SignatureVerificationError as e:
            logger.error("Invalid webhook signature")
            raise AppException(
                code="INVALID_WEBHOOK_SIGNATURE",
                message="Webhook signature verification failed.",
                status_code=400,
            ) from e

        event_type = event["type"]
        logger.info("Received webhook event", extra={"type": event_type})

        # Process the event
        handler = self._event_handlers.get(event_type)
        if handler:
            await handler(db, event["data"]["object"])
        else:
            logger.debug("No handler for event type", extra={"type": event_type})

        return event_type

    async def _handle_checkout_completed(self, db: AsyncSession, session: dict) -> None:
        """Handle checkout.session.completed event."""
        user_id = session.get("client_reference_id") or session.get("metadata", {}).get("user_id")
        if not user_id:
            logger.error("No user_id in checkout session", extra={"session_id": session.get("id")})
            return

        # Create payment record
        payment = Payment(
            user_id=user_id,
            stripe_payment_id=session.get("payment_intent"),
            amount=Decimal(str(session.get("amount_total", 0))) / 100,
            currency=session.get("currency", "usd").upper(),
            payment_type="subscription",
            status="completed",
        )
        db.add(payment)

        # Create subscription record
        subscription_id = session.get("subscription")
        if subscription_id:
            # Get subscription details from Stripe
            try:
                stripe_sub = stripe.Subscription.retrieve(subscription_id)
                plan_name = STRIPE_PRICE_TO_PLAN.get(
                    stripe_sub["items"]["data"][0]["price"]["id"], "unknown"
                )

                sub = Subscription(
                    user_id=user_id,
                    plan_name=plan_name,
                    stripe_subscription_id=subscription_id,
                    status="active",
                    start_date=datetime.fromtimestamp(
                        stripe_sub["current_period_start"], tz=timezone.utc
                    ),
                    end_date=datetime.fromtimestamp(
                        stripe_sub["current_period_end"], tz=timezone.utc
                    ),
                )
                db.add(sub)
                logger.info(
                    "Created subscription",
                    extra={"user_id": user_id, "plan": plan_name},
                )
            except stripe.StripeError as e:
                logger.error("Failed to retrieve subscription", extra={"error": str(e)})

        await db.flush()

    async def _handle_subscription_updated(self, db: AsyncSession, subscription: dict) -> None:
        """Handle customer.subscription.updated event."""
        stripe_sub_id = subscription.get("id")
        status = subscription.get("status")

        # Find the local subscription record
        from sqlalchemy import select
        result = await db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == stripe_sub_id
            )
        )
        sub = result.scalar_one_or_none()

        if sub and status:
            sub.status = status
            if subscription.get("current_period_start"):
                sub.start_date = datetime.fromtimestamp(
                    subscription["current_period_start"], tz=timezone.utc
                )
            if subscription.get("current_period_end"):
                sub.end_date = datetime.fromtimestamp(
                    subscription["current_period_end"], tz=timezone.utc
                )
            logger.info(
                "Updated subscription",
                extra={"stripe_id": stripe_sub_id, "status": status},
            )
        await db.flush()

    async def _handle_subscription_deleted(self, db: AsyncSession, subscription: dict) -> None:
        """Handle customer.subscription.deleted event."""
        stripe_sub_id = subscription.get("id")

        from sqlalchemy import select
        result = await db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == stripe_sub_id
            )
        )
        sub = result.scalar_one_or_none()

        if sub:
            sub.status = "canceled"
            sub.end_date = datetime.now(timezone.utc)
            logger.info(
                "Canceled subscription",
                extra={"stripe_id": stripe_sub_id},
            )
        await db.flush()

    # Event handler registry
    _event_handlers = {
        "checkout.session.completed": _handle_checkout_completed,
        "customer.subscription.updated": _handle_subscription_updated,
        "customer.subscription.deleted": _handle_subscription_deleted,
    }
