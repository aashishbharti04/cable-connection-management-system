"""Database engine, session factory and the declarative base.

Uses SQLAlchemy 2.0. The engine is built from ``settings.database_url`` so the
exact same code runs against SQLite (default), PostgreSQL or MySQL by changing
one environment variable.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

# SQLite needs ``check_same_thread=False`` so a connection can be shared across
# the threads FastAPI uses; other engines ignore this argument.
_connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(
    settings.database_url,
    connect_args=_connect_args,
    pool_pre_ping=True,
    echo=False,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Declarative base class for all ORM models."""


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a database session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables idempotently.

    Unlike the original scripts (which crashed on the second run because they
    issued an unconditional ``CREATE TABLE``), this is safe to call on every
    startup — existing tables are left untouched.
    """
    # Import models so they are registered on ``Base.metadata`` before create_all.
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
