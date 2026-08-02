"""
Extraction Model

Every processed document generates a record. Stores metadata, processing
information, and extracted structured data. Uploaded documents are not
permanently stored by default (privacy requirement).
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Extraction(Base):
    """A record of a processed document."""

    __tablename__ = "extractions"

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
    company_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("companies.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    document_type: Mapped[str] = mapped_column(String(50), default="invoice", nullable=False)
    num_pages: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    vendor_name: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="processing", nullable=False, index=True)
    error_details: Mapped[str] = mapped_column(Text, nullable=True)
    destination_used: Mapped[str] = mapped_column(String(50), nullable=True)
    processing_duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    extracted_data: Mapped[str] = mapped_column(Text, nullable=True)  # JSON string
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships
    user = relationship("User", back_populates="extractions")
    company = relationship("Company", back_populates="extractions")

    def __repr__(self) -> str:
        return (
            f"<Extraction(id={self.id}, user_id={self.user_id}, "
            f"file={self.filename}, status={self.status})>"
        )
