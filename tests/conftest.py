"""
pytest fixtures shared across all Dog Management System test modules.

SCRUM-101: Provides an isolated SQLite test database (separate file from dev DB),
creates all tables once per session, clears all rows before each test function
for full isolation, and overrides the FastAPI get_db dependency so every request
goes through the same test session.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import models so Base.metadata knows about all tables before create_all.
import app.models  # noqa: F401

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_dog_management.db"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Create all tables once for the entire test session; drop them afterward."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture(autouse=True)
def clean_tables():
    """Truncate every table before each test to guarantee full isolation."""
    with test_engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())
    yield


@pytest.fixture
def db_session():
    """Yield a SQLAlchemy session connected to the test DB."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session):
    """Yield a FastAPI TestClient with the get_db dependency overridden to use the
    test session so all HTTP requests share the same in-process SQLite DB."""

    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
