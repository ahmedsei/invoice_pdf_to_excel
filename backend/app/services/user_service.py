"""
User Service

Handles user management, usage tracking, and quota enforcement.
Part of Finance DataLink — Financial Document Processing Platform.
All document content is ephemeral — only metadata is stored.
"""

import logging
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.subscription import Subscription
from app.models.usage_record import UsageRecord
from app.utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

# Free plan configuration
FREE_PLAN_NAME = "free"
FREE_PLAN_LIMIT = 10  # documents per month

# Plan limits mapping
PLAN_LIMITS: dict[str, int] = {
    "free": 10,
    "starter": 100,
    "professional": 500,
    "business": 2000,
    "enterprise": 999999,  # effectively unlimited
}


class UserService:
    """Service for user management and usage tracking."""

    # ------------------------------------------------------------------
    # User CRUD
    # ------------------------------------------------------------------

    def get_or_create_user(self, db: Session, email: str) -> User:
        """
        Find a user by email or create a new one.

        Args:
            db: Database session.
            email: User email address.

        Returns:
            The existing or newly created User.
        """
        # Try to find existing user
        result = db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if user:
            logger.debug("Found existing user", extra={"user_id": user.id, "email": email})
            return user

        # Create new user
        user = User(email=email)
        db.add(user)
        db.flush()
        logger.info("Created new user", extra={"user_id": user.id, "email": email})
        return user

    def get_user_by_id(self, db: Session, user_id: str) -> User:
        """
        Get a user by their ID.

        Args:
            db: Database session.
            user_id: The user's UUID.

        Returns:
            The User object.

        Raises:
            NotFoundError: If the user is not found.
        """
        result = db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundError(resource="User", details={"user_id": user_id})
        return user

    # ------------------------------------------------------------------
    # Usage Tracking
    # ------------------------------------------------------------------

    def get_current_usage(self, db: Session, user_id: str) -> tuple[int, int, date, date]:
        """
        Get the user's current billing period usage.

        Args:
            db: Database session.
            user_id: The user's UUID.

        Returns:
            Tuple of (total_conversions, limit, period_start, period_end).
        """
        now = datetime.now(timezone.utc)
        today = now.date()

        # Determine billing period (monthly, starting from first usage or subscription)
        # For free users, the period is the current calendar month
        period_start = today.replace(day=1)
        if today.month == 12:
            period_end = today.replace(year=today.year + 1, month=1, day=1)
        else:
            period_end = today.replace(month=today.month + 1, day=1)

        # Get usage record for current period
        result = db.execute(
            select(func.coalesce(func.sum(UsageRecord.invoice_count), 0))
            .where(
                UsageRecord.user_id == user_id,
                UsageRecord.period_start >= period_start,
                UsageRecord.period_end <= period_end,
            )
        )
        total_conversions = result.scalar() or 0

        # Get user's plan limit
        limit = self._get_user_limit(db, user_id)

        return total_conversions, limit, period_start, period_end

    def check_quota(self, db: Session, user_id: str) -> bool:
        """
        Check if a user has remaining conversions in their quota.

        Args:
            db: Database session.
            user_id: The user's UUID.

        Returns:
            True if the user has remaining conversions, False otherwise.
        """
        total, limit, _, _ = self.get_current_usage(db, user_id)
        return total < limit

    def increment_usage(self, db: Session, user_id: str) -> None:
        """
        Increment the user's usage count for the current period.

        Creates a new usage record if one doesn't exist for the current period.

        Args:
            db: Database session.
            user_id: The user's UUID.
        """
        now = datetime.now(timezone.utc)
        today = now.date()

        period_start = today.replace(day=1)
        if today.month == 12:
            period_end = today.replace(year=today.year + 1, month=1, day=1)
        else:
            period_end = today.replace(month=today.month + 1, day=1)

        # Find existing record for this period
        result = db.execute(
            select(UsageRecord).where(
                UsageRecord.user_id == user_id,
                UsageRecord.period_start == period_start,
                UsageRecord.period_end == period_end,
            )
        )
        record = result.scalar_one_or_none()

        if record:
            record.invoice_count += 1
        else:
            record = UsageRecord(
                user_id=user_id,
                invoice_count=1,
                period_start=period_start,
                period_end=period_end,
            )
            db.add(record)

        db.flush()
        logger.debug(
            "Incremented usage",
            extra={"user_id": user_id, "new_count": record.invoice_count},
        )

    # ------------------------------------------------------------------
    # Plan & Limit Helpers
    # ------------------------------------------------------------------

    def _get_user_limit(self, db: Session, user_id: str) -> int:
        """
        Get the conversion limit for a user based on their active subscription.

        Args:
            db: Database session.
            user_id: The user's UUID.

        Returns:
            The maximum number of conversions allowed in the current period.
        """
        # Check for an active subscription
        now = datetime.now(timezone.utc)
        result = db.execute(
            select(Subscription).where(
                Subscription.user_id == user_id,
                Subscription.status == "active",
                Subscription.start_date <= now,
                (Subscription.end_date.is_(None) | (Subscription.end_date >= now)),
            )
        )
        subscription = result.scalar_one_or_none()

        if subscription:
            return PLAN_LIMITS.get(subscription.plan_name, FREE_PLAN_LIMIT)

        return FREE_PLAN_LIMIT

    def get_user_plan_name(self, db: Session, user_id: str) -> str:
        """
        Get the user's current plan name.

        Args:
            db: Database session.
            user_id: The user's UUID.

        Returns:
            The plan name (e.g., "free", "starter", "professional", "enterprise").
        """
        now = datetime.now(timezone.utc)
        result = db.execute(
            select(Subscription).where(
                Subscription.user_id == user_id,
                Subscription.status == "active",
                Subscription.start_date <= now,
                (Subscription.end_date.is_(None) | (Subscription.end_date >= now)),
            )
        )
        subscription = result.scalar_one_or_none()

        if subscription:
            return subscription.plan_name

        return FREE_PLAN_NAME
