"""
Download Model

Tracks every invoice conversion with metadata only.
No invoice content, extracted data, or file storage URLs are stored.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Download(Base):
    """Record of an invoice conversion/download event."""

    __tablename__ = "downloads"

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
    filename: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    payment_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    processing_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    # Relationships
    user = relationship("User", back_populates="downloads")

    def __repr__(self) -> str:
        return (
            f"<Download(id={self.id}, user_id={self.user_id}, "
            f"file={self.filename}, status={self.processing_status})>"
        )
