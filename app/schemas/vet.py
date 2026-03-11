"""
Pydantic schemas for the Vet resource.

SCRUM-101: Input validation and serialization for Vet CRUD endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class VetBase(BaseModel):
    """Shared fields present on every Vet payload."""

    first_name: str
    last_name: str
    license_number: str
    clinic_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class VetCreate(VetBase):
    """Request body for POST /vets – all base fields required."""

    pass


class VetUpdate(BaseModel):
    """Request body for PATCH /vets/{id} – every field is optional."""

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    license_number: Optional[str] = None
    clinic_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class VetResponse(VetBase):
    """Response schema for Vet; reads directly from the ORM instance."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
