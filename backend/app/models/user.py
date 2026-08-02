"""
User Model

Stores user identity and account information. Each user has a unique UUID.
Email is NOT the primary identifier. No invoice content is ever stored —
only metadata.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class User(Base):
    """Registered user of the Finance DataLink service."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    full_name: Mapped[str] = mapped_column(String(255), nullable=True)
    profile_image_url: Mapped[str] = mapped_column(String(500), nullable=True)
    company_name: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False,
    )
    subscription_plan: Mapped[str] = mapped_column(
        String(50),
        default="free",
        nullable=False,
    )
    credit_balance: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    registered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    last_login_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    subscriptions = relationship("Subscription", back_populates="user", lazy="selectin")
    payments = relationship("Payment", back_populates="user", lazy="selectin")
    downloads = relationship("Download", back_populates="user", lazy="selectin")
    usage_records = relationship("UsageRecord", back_populates="user", lazy="selectin")
    company_memberships = relationship(
        "CompanyMember", back_populates="user", lazy="selectin"
    )
    credit_transactions = relationship(
        "CreditTransaction", back_populates="user", lazy="selectin"
    )
    extractions = relationship("Extraction", back_populates="user", lazy="selectin")
    connected_accounts = relationship(
        "ConnectedAccount", back_populates="user", lazy="selectin"
    )
    destinations = relationship("Destination", back_populates="user", lazy="selectin")
    login_history = relationship("LoginHistory", back_populates="user", lazy="selectin")
    sessions = relationship("Session", back_populates="user", lazy="selectin")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, status={self.status})>"
