"""
Database configuration and session management.
Uses SQLAlchemy for ORM operations.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import get_settings

settings = get_settings()

# Create SQLAlchemy engine
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # Verify connection before using
    pool_size=5,
    max_overflow=10
)

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

# Base class for all models
class Base(DeclarativeBase):
    pass


def get_db():
    """
    Dependency that provides a database session.
    Ensures proper cleanup after request is complete.
    Rolls back on errors to maintain transaction integrity.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
