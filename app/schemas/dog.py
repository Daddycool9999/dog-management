"""
Pydantic schemas for the Dog resource.

SCRUM-101: Input validation and serialization for Dog CRUD endpoints.
DogSex mirrors the CHECK constraint in migrations/sqlite/003_create_dogs.sql.
"""

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class DogSex(str, Enum):
    """Valid values for a dog's biological sex, matching the SQLite CHECK constraint."""

    male = "male"
    female = "female"
    unknown = "unknown"


class DogBase(BaseModel):
    """Shared fields present on every Dog payload."""

    name: str
    owner_id: str
    breed: Optional[str] = None
    date_of_birth: Optional[date] = None
    sex: Optional[DogSex] = None
    weight_kg: Optional[Decimal] = None
    microchip_number: Optional[str] = None

    @field_validator("weight_kg")
    @classmethod
    def weight_must_be_positive(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Mirrors the CHECK constraint weight_kg > 0."""
        if v is not None and v <= 0:
            raise ValueError("weight_kg must be greater than 0")
        return v


class DogCreate(DogBase):
    """Request body for POST /dogs."""

    pass


class DogUpdate(BaseModel):
    """Request body for PATCH /dogs/{id} – every field is optional."""

    name: Optional[str] = None
    owner_id: Optional[str] = None
    breed: Optional[str] = None
    date_of_birth: Optional[date] = None
    sex: Optional[DogSex] = None
    weight_kg: Optional[Decimal] = None
    microchip_number: Optional[str] = None

    @field_validator("weight_kg")
    @classmethod
    def weight_must_be_positive(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        if v is not None and v <= 0:
            raise ValueError("weight_kg must be greater than 0")
        return v


class DogResponse(DogBase):
    """Response schema for Dog; reads directly from the ORM instance."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
