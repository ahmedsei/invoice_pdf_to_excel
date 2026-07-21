"""
Usage Record Model

Tracks invoice usage against user limits per billing period.
Enforces free quota and subscription limits.
"""

import uuid
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class UsageRecord(Base):
    """Usage record for a user in a given billing period."""

    __tablename__ = "usage_records"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    invoice_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    period_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    period_end: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="usage_records")

    def __repr__(self) -> str:
        return (
            f"<UsageRecord(id={self.id}, user_id={self.user_id}, "
            f"count={self.invoice_count}, period={self.period_start} to {self.period_end})>"
        )
