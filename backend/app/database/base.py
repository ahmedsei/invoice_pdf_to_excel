"""
SQLAlchemy Declarative Base

Provides the base class for all ORM models and a common metadata object
for Alembic migration autogeneration.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass
