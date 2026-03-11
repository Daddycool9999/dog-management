"""
Database configuration for the Dog Database Management System.

SCRUM-101: Provides SQLAlchemy engine, session factory, declarative base,
and a FastAPI dependency for injecting DB sessions into route handlers.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Default to SQLite for development; override via DATABASE_URL env var for production.
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./dog_management.db")

# SQLite requires check_same_thread=False so FastAPI's thread pool can share connections.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Shared declarative base – all ORM models must inherit from this.
Base = declarative_base()


def get_db():
    """FastAPI dependency: yield a SQLAlchemy session, closing it on exit.

    Usage::

        @router.get("/")
        def list_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
