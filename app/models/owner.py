"""
SQLAlchemy ORM model for the `owners` table.

SCRUM-101: Reflects the schema defined in migrations/sqlite/001_create_owners.sql.
Each owner may own multiple dogs (one-to-many via Dog.owner_id).
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Owner(Base):
    """Represents a dog owner stored in the `owners` table."""

    __tablename__ = "owners"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    phone = Column(String(50), nullable=True)
    address = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # One owner → many dogs; RESTRICT prevents deleting an owner who still has dogs.
    dogs = relationship("Dog", back_populates="owner")
