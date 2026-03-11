"""
SQLAlchemy ORM model for the `vets` table.

SCRUM-101: Reflects the schema defined in migrations/sqlite/002_create_vets.sql.
Vets are referenced by DogVaccination records as the administering clinician.
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String
from sqlalchemy.orm import relationship

from app.database import Base


class Vet(Base):
    """Represents a veterinarian stored in the `vets` table."""

    __tablename__ = "vets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    clinic_name = Column(String(200), nullable=True)
    email = Column(String(255), nullable=True, unique=True)
    phone = Column(String(50), nullable=True)
    license_number = Column(String(100), nullable=False, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # One vet → many vaccination records; RESTRICT prevents deleting a vet with records.
    dog_vaccinations = relationship("DogVaccination", back_populates="vet")
