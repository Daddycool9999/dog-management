"""
FastAPI application entry point for the Dog Database Management System.

SCRUM-101: Registers all CRUD routers, configures OpenAPI metadata, and
ensures all database tables are created on startup (SQLite dev mode).

OpenAPI / Swagger UI is available at /docs.
ReDoc is available at /redoc.
"""

from fastapi import FastAPI

# Import models before create_all so their metadata is registered with Base.
import app.models  # noqa: F401 – side-effect import registers all ORM models

from app.database import Base, engine
from app.routes import dog_vaccinations, dogs, owners, vaccinations, vets

app = FastAPI(
    title="Dog Database Management System",
    description=(
        "RESTful CRUD API for managing dogs, their owners, veterinarians, "
        "and vaccination records.\n\n"
        "**SCRUM-101** – implemented with FastAPI, SQLAlchemy ORM (SQLite), "
        "and Pydantic v2 validation."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "Dog Management Team",
    },
    license_info={
        "name": "MIT",
    },
)

# ---------------------------------------------------------------------------
# Database bootstrap
# ---------------------------------------------------------------------------
# Create all tables if they do not exist. In a production deployment this
# would be replaced by Alembic migrations; for dev SQLite this is sufficient.
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# Router registration
# ---------------------------------------------------------------------------
_API_PREFIX = "/api/v1"

app.include_router(owners.router, prefix=_API_PREFIX)
app.include_router(vets.router, prefix=_API_PREFIX)
app.include_router(dogs.router, prefix=_API_PREFIX)
app.include_router(vaccinations.router, prefix=_API_PREFIX)
app.include_router(dog_vaccinations.router, prefix=_API_PREFIX)


# ---------------------------------------------------------------------------
# Health / root endpoints
# ---------------------------------------------------------------------------

@app.get("/", tags=["Health"], summary="Root health check")
def root() -> dict:
    """Return a simple liveness response."""
    return {"status": "ok", "service": "Dog Database Management System"}


@app.get("/health", tags=["Health"], summary="Health check")
def health() -> dict:
    """Kubernetes-style health probe."""
    return {"status": "healthy"}
