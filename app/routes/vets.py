"""
CRUD route handlers for the Vet resource.

SCRUM-101: Implements GET (list + detail), POST, PATCH, DELETE for /api/v1/vets.
Error handling:
  - 404 when the requested vet does not exist.
  - 409 on duplicate email or license_number.
  - 409 when attempting to delete a vet who has vaccination records.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.vet import Vet
from app.schemas.vet import VetCreate, VetResponse, VetUpdate

router = APIRouter(prefix="/vets", tags=["Vets"])


@router.get(
    "/",
    response_model=List[VetResponse],
    summary="List all vets",
)
def list_vets(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)) -> List[Vet]:
    """Retrieve vets with optional pagination."""
    return db.query(Vet).offset(skip).limit(limit).all()


@router.post(
    "/",
    response_model=VetResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a vet",
    description="Register a new veterinarian. Email and license_number must be unique.",
)
def create_vet(vet_in: VetCreate, db: Session = Depends(get_db)) -> Vet:
    """Create and persist a new Vet record."""
    db_vet = Vet(**vet_in.model_dump())
    db.add(db_vet)
    try:
        db.commit()
        db.refresh(db_vet)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vet with this email or license number already exists.",
        )
    return db_vet


@router.get(
    "/{vet_id}",
    response_model=VetResponse,
    summary="Get a vet",
)
def get_vet(vet_id: str, db: Session = Depends(get_db)) -> Vet:
    """Fetch one Vet or raise 404."""
    vet = db.query(Vet).filter(Vet.id == vet_id).first()
    if vet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vet '{vet_id}' not found.",
        )
    return vet


@router.patch(
    "/{vet_id}",
    response_model=VetResponse,
    summary="Update a vet",
)
def update_vet(vet_id: str, vet_update: VetUpdate, db: Session = Depends(get_db)) -> Vet:
    """Apply a partial update to an existing Vet record."""
    vet = db.query(Vet).filter(Vet.id == vet_id).first()
    if vet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vet '{vet_id}' not found.",
        )
    for field, value in vet_update.model_dump(exclude_unset=True).items():
        setattr(vet, field, value)
    try:
        db.commit()
        db.refresh(vet)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vet with this email or license number already exists.",
        )
    return vet


@router.delete(
    "/{vet_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a vet",
)
def delete_vet(vet_id: str, db: Session = Depends(get_db)) -> None:
    """Remove a Vet record. Returns 204 on success."""
    vet = db.query(Vet).filter(Vet.id == vet_id).first()
    if vet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vet '{vet_id}' not found.",
        )
    try:
        db.delete(vet)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete vet: they have associated vaccination records.",
        )
