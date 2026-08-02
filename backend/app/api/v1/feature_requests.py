"""
Feature Request Endpoints

- POST /api/v1/feature-requests — Submit a "Notify Me" request for a feature
- GET  /api/v1/feature-requests/counts — Get request counts per feature (admin)
"""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.feature_request import (
    CreateFeatureRequest,
    FeatureRequestCount,
    FeatureRequestResponse,
)
from app.services.feature_request_service import FeatureRequestService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Feature Requests"])

feature_request_service = FeatureRequestService()


@router.post(
    "/feature-requests",
    response_model=FeatureRequestResponse,
    status_code=201,
)
def create_feature_request(
    request: CreateFeatureRequest,
    db: Session = Depends(get_db),
):
    """
    Submit a "Notify Me" request for an upcoming feature.

    Users can request to be notified when a specific document type
    (e.g., receipts, bank statements) becomes available. This helps
    gauge demand and prioritize development.

    If the same email already requested the same feature, the existing
    request is returned (no duplicate).

    Args:
        request: Feature notification request with email and feature details.
        db: Database session (injected).

    Returns:
        FeatureRequestResponse with a confirmation message.
    """
    feature_request = feature_request_service.create_request(
        db=db,
        email=request.email,
        feature_key=request.feature_key,
        feature_name=request.feature_name,
    )

    # Check if it was already requested
    now = datetime.now(timezone.utc)
    is_recent = (now - feature_request.created_at).total_seconds() < 5

    if is_recent:
        message = f"You'll be notified when {request.feature_name} support is available!"
    else:
        message = f"You're already on the notification list for {request.feature_name}. We'll let you know when it's ready!"

    return FeatureRequestResponse(
        id=feature_request.id,
        email=feature_request.email,
        feature_key=feature_request.feature_key,
        feature_name=feature_request.feature_name,
        created_at=feature_request.created_at,
        message=message,
    )


@router.get(
    "/feature-requests/counts",
    response_model=list[FeatureRequestCount],
)
def get_feature_request_counts(
    db: Session = Depends(get_db),
):
    """
    Get the count of notification requests for each feature.

    Returns features sorted by demand (highest first).
    Useful for understanding which features users want most.

    Args:
        db: Database session (injected).

    Returns:
        List of FeatureRequestCount sorted by request_count descending.
    """
    counts = feature_request_service.get_request_counts(db)
    return [
        FeatureRequestCount(
            feature_key=item["feature_key"],
            feature_name=item["feature_name"],
            request_count=item["request_count"],
        )
        for item in counts
    ]
