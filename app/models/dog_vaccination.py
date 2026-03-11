"""
SQLAlchemy ORM model for the `dog_vaccinations` join table.

SCRUM-101: Reflects the schema defined in migrations/sqlite/005_create_dog_vaccinations.sql.
Captures the full audit trail for each vaccination event: which dog received which
vaccine, administered by which vet, on what date, and when it expires.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class DogVaccination(Base):
    """Records a single vaccination administration event in `dog_vaccinations`."""

    __tablename__ = "dog_vaccinations"
    __table_args__ = (
        # Mirrors the SQLite migration CHECK: expiry must be after administration date.
        CheckConstraint(
            "expires_at > administered_at", name="chk_dv_expires_after_administered"
        ),
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    dog_id = Column(
        String(36),
        ForeignKey("dogs.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    vaccination_id = Column(
        String(36),
        ForeignKey("vaccinations.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    vet_id = Column(
        String(36),
        ForeignKey("vets.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    administered_at = Column(Date, nullable=False)
    expires_at = Column(Date, nullable=True)
    batch_number = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    dog = relationship("Dog", back_populates="dog_vaccinations")
    vaccination = relationship("Vaccination", back_populates="dog_vaccinations")
    vet = relationship("Vet", back_populates="dog_vaccinations")
