"""
Pydantic schemas for the Vaccination resource (catalogue / reference table).

SCRUM-101: Input validation and serialization for Vaccination CRUD endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class VaccinationBase(BaseModel):
    """Shared fields present on every Vaccination payload."""

    name: str
    description: Optional[str] = None
    manufacturer: Optional[str] = None
    typical_validity_months: Optional[int] = None

    @field_validator("typical_validity_months")
    @classmethod
    def validity_must_be_positive(cls, v: Optional[int]) -> Optional[int]:
        """Mirrors the CHECK constraint typical_validity_months > 0."""
        if v is not None and v <= 0:
            raise ValueError("typical_validity_months must be greater than 0")
        return v


class VaccinationCreate(VaccinationBase):
    """Request body for POST /vaccinations."""

    pass


class VaccinationUpdate(BaseModel):
    """Request body for PATCH /vaccinations/{id} – every field is optional."""

    name: Optional[str] = None
    description: Optional[str] = None
    manufacturer: Optional[str] = None
    typical_validity_months: Optional[int] = None

    @field_validator("typical_validity_months")
    @classmethod
    def validity_must_be_positive(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v <= 0:
            raise ValueError("typical_validity_months must be greater than 0")
        return v


class VaccinationResponse(VaccinationBase):
    """Response schema for Vaccination; reads directly from the ORM instance."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
