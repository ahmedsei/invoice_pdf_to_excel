"""
Feature Request Model

Stores user email and the feature they want to be notified about.
Used to gauge demand and prioritize which document types to build next.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class FeatureRequest(Base):
    """User request to be notified when a specific feature is available."""

    __tablename__ = "feature_requests"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )
    feature_key: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
        comment="Unique identifier for the feature (e.g., 'receipts', 'bank_statements')",
    )
    feature_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Human-readable feature name (e.g., 'Receipts', 'Bank Statements')",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Prevent duplicate requests from the same email for the same feature
    __table_args__ = (
        UniqueConstraint("email", "feature_key", name="uq_email_feature"),
    )

    def __repr__(self) -> str:
        return f"<FeatureRequest(email={self.email}, feature={self.feature_key})>"
