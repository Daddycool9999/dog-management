"""
SQLAlchemy ORM model for the `vaccinations` reference table.

SCRUM-101: Reflects the schema defined in migrations/sqlite/004_create_vaccinations.sql.
This is a catalogue of vaccination *types*; individual administrations live in
the `dog_vaccinations` join table.
"""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, Column, DateTime, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Vaccination(Base):
    """Represents a vaccination type in the `vaccinations` catalogue table."""

    __tablename__ = "vaccinations"
    __table_args__ = (
        CheckConstraint(
            "typical_validity_months > 0", name="chk_vaccination_validity_positive"
        ),
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(200), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    manufacturer = Column(String(200), nullable=True)
    typical_validity_months = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # One vaccination type → many administration records.
    dog_vaccinations = relationship("DogVaccination", back_populates="vaccination")
