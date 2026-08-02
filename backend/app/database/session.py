"""
Database Session Management

Provides:
- Synchronous SQLAlchemy engine and session factory (avoids greenlet dependency)
- Dependency injection for FastAPI route handlers
- Session lifecycle management
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

# ---------------------------------------------------------------------------
# Engine & Session Factory
# ---------------------------------------------------------------------------

_database_url = settings.DATABASE_URL

if _database_url:
    engine = create_engine(
        _database_url,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        echo=settings.DEBUG,
    )
else:
    engine = None  # No database configured — run without persistence

SessionFactory = sessionmaker(
    bind=engine,
    class_=Session,
    expire_on_commit=False,
)


# ---------------------------------------------------------------------------
# Dependency: Get DB Session
# ---------------------------------------------------------------------------


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session.

    Usage in route handlers:
        def my_endpoint(db: Session = Depends(get_db)):
            ...

    The session is automatically closed when the request finishes.
    """
    if engine is None:
        raise RuntimeError(
            "DATABASE_URL is not configured. "
            "Set DATABASE_URL in your .env file to use database features."
        )

    with SessionFactory() as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
