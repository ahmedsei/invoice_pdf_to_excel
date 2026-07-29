"""
Feature Request Service

Handles "Notify Me" requests for upcoming features.
Tracks which features users want to be notified about to help
prioritize development based on demand.
"""

import logging
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.feature_request import FeatureRequest
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)


class FeatureRequestService:
    """Service for managing feature notification requests."""

    async def create_request(
        self,
        db: AsyncSession,
        email: str,
        feature_key: str,
        feature_name: str,
    ) -> FeatureRequest:
        """
        Create a new feature notification request.

        If the user has already requested this feature, returns the existing
        request instead of creating a duplicate.

        Args:
            db: Database session.
            email: User email address.
            feature_key: Unique feature identifier (e.g., 'receipts').
            feature_name: Human-readable feature name (e.g., 'Receipts').

        Returns:
            The FeatureRequest (new or existing).
        """
        # Check if this email already requested this feature
        result = await db.execute(
            select(FeatureRequest).where(
                FeatureRequest.email == email,
                FeatureRequest.feature_key == feature_key,
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            logger.info(
                "User already requested feature notification",
                extra={"email": email, "feature": feature_key},
            )
            return existing

        # Create new request
        request = FeatureRequest(
            email=email,
            feature_key=feature_key,
            feature_name=feature_name,
        )
        db.add(request)
        await db.flush()

        logger.info(
            "Feature notification request created",
            extra={
                "email": email,
                "feature": feature_key,
                "request_id": request.id,
            },
        )

        return request

    async def get_request_counts(
        self,
        db: AsyncSession,
    ) -> list[dict]:
        """
        Get the count of notification requests for each feature.

        Useful for the admin dashboard to see which features are most in demand.

        Args:
            db: Database session.

        Returns:
            List of dicts with feature_key, feature_name, and request_count.
        """
        result = await db.execute(
            select(
                FeatureRequest.feature_key,
                FeatureRequest.feature_name,
                func.count(FeatureRequest.id).label("request_count"),
            )
            .group_by(FeatureRequest.feature_key, FeatureRequest.feature_name)
            .order_by(func.count(FeatureRequest.id).desc())
        )

        rows = result.all()
        return [
            {
                "feature_key": row.feature_key,
                "feature_name": row.feature_name,
                "request_count": row.request_count,
            }
            for row in rows
        ]

    async def get_request_count_for_feature(
        self,
        db: AsyncSession,
        feature_key: str,
    ) -> int:
        """
        Get the number of notification requests for a specific feature.

        Args:
            db: Database session.
            feature_key: The feature identifier.

        Returns:
            The count of requests.
        """
        result = await db.execute(
            select(func.count(FeatureRequest.id)).where(
                FeatureRequest.feature_key == feature_key
            )
        )
        return result.scalar() or 0
