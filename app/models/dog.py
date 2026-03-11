"""
SQLAlchemy ORM model for the `dogs` table.

SCRUM-101: Reflects the schema defined in migrations/sqlite/003_create_dogs.sql.
A dog belongs to exactly one owner and may have many vaccination records.
Sex is stored as a plain string with a CHECK constraint (SQLite-compatible).
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Dog(Base):
    """Represents a dog stored in the `dogs` table."""

    __tablename__ = "dogs"
    __table_args__ = (
        # Mirror the CHECK constraints from the SQLite migration.
        CheckConstraint("sex IN ('male', 'female', 'unknown')", name="chk_dog_sex"),
        CheckConstraint("weight_kg > 0", name="chk_dog_weight_positive"),
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    breed = Column(String(100), nullable=True)
    date_of_birth = Column(Date, nullable=True)
    # sex is validated at the Pydantic layer (DogSex enum) and at the DB layer (CHECK).
    sex = Column(String(10), nullable=True)
    weight_kg = Column(Numeric(6, 2), nullable=True)
    microchip_number = Column(String(50), nullable=True, unique=True)
    owner_id = Column(
        String(36),
        ForeignKey("owners.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    owner = relationship("Owner", back_populates="dogs")
    # CASCADE: deleting a dog removes all its vaccination records.
    dog_vaccinations = relationship(
        "DogVaccination", back_populates="dog", cascade="all, delete-orphan"
    )
