"""
Pydantic schemas for the Owner resource.

SCRUM-101: Input validation and serialization for Owner CRUD endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class OwnerBase(BaseModel):
    """Shared fields present on every Owner payload."""

    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None


class OwnerCreate(OwnerBase):
    """Request body for POST /owners – all base fields required."""

    pass


class OwnerUpdate(BaseModel):
    """Request body for PATCH /owners/{id} – every field is optional."""

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class OwnerResponse(OwnerBase):
    """Response schema for Owner; reads directly from the ORM instance."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
