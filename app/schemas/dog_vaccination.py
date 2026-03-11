"""
Pydantic schemas for the DogVaccination resource (administration records).

SCRUM-101: Input validation and serialization for DogVaccination CRUD endpoints.
The expiry/administration date ordering constraint from the migration is enforced
here at the Pydantic layer in addition to the DB-level CHECK constraint.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, model_validator


class DogVaccinationBase(BaseModel):
    """Shared fields present on every DogVaccination payload."""

    dog_id: str
    vaccination_id: str
    vet_id: str
    administered_at: date
    expires_at: Optional[date] = None
    batch_number: Optional[str] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def expires_must_be_after_administered(self) -> "DogVaccinationBase":
        """Mirrors CHECK: expires_at > administered_at."""
        if self.expires_at is not None and self.expires_at <= self.administered_at:
            raise ValueError("expires_at must be after administered_at")
        return self


class DogVaccinationCreate(DogVaccinationBase):
    """Request body for POST /dog-vaccinations."""

    pass


class DogVaccinationUpdate(BaseModel):
    """Request body for PATCH /dog-vaccinations/{id} – every field is optional."""

    vet_id: Optional[str] = None
    administered_at: Optional[date] = None
    expires_at: Optional[date] = None
    batch_number: Optional[str] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def expires_must_be_after_administered(self) -> "DogVaccinationUpdate":
        """Only validate the ordering when both dates are supplied in the patch."""
        if (
            self.expires_at is not None
            and self.administered_at is not None
            and self.expires_at <= self.administered_at
        ):
            raise ValueError("expires_at must be after administered_at")
        return self


class DogVaccinationResponse(DogVaccinationBase):
    """Response schema for DogVaccination; reads directly from the ORM instance."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
