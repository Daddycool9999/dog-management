"""
CRUD route handlers for the Vaccination resource (catalogue).

SCRUM-101: Implements GET (list + detail), POST, PATCH, DELETE for /api/v1/vaccinations.
Error handling:
  - 404 when the requested vaccination type does not exist.
  - 409 on duplicate name.
  - 409 when attempting to delete a vaccination type that has administration records.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.vaccination import Vaccination
from app.schemas.vaccination import VaccinationCreate, VaccinationResponse, VaccinationUpdate

router = APIRouter(prefix="/vaccinations", tags=["Vaccinations"])


@router.get(
    "/",
    response_model=List[VaccinationResponse],
    summary="List all vaccination types",
)
def list_vaccinations(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
) -> List[Vaccination]:
    """Retrieve vaccination catalogue entries with optional pagination."""
    return db.query(Vaccination).offset(skip).limit(limit).all()


@router.post(
    "/",
    response_model=VaccinationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a vaccination type",
    description="Add a new vaccination type to the catalogue. Name must be unique.",
)
def create_vaccination(
    vaccination_in: VaccinationCreate, db: Session = Depends(get_db)
) -> Vaccination:
    """Create and persist a new Vaccination record."""
    db_vaccination = Vaccination(**vaccination_in.model_dump())
    db.add(db_vaccination)
    try:
        db.commit()
        db.refresh(db_vaccination)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vaccination type with this name already exists.",
        )
    return db_vaccination


@router.get(
    "/{vaccination_id}",
    response_model=VaccinationResponse,
    summary="Get a vaccination type",
)
def get_vaccination(vaccination_id: str, db: Session = Depends(get_db)) -> Vaccination:
    """Fetch one Vaccination catalogue entry or raise 404."""
    vaccination = db.query(Vaccination).filter(Vaccination.id == vaccination_id).first()
    if vaccination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vaccination '{vaccination_id}' not found.",
        )
    return vaccination


@router.patch(
    "/{vaccination_id}",
    response_model=VaccinationResponse,
    summary="Update a vaccination type",
)
def update_vaccination(
    vaccination_id: str,
    vaccination_update: VaccinationUpdate,
    db: Session = Depends(get_db),
) -> Vaccination:
    """Apply a partial update to an existing Vaccination catalogue entry."""
    vaccination = db.query(Vaccination).filter(Vaccination.id == vaccination_id).first()
    if vaccination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vaccination '{vaccination_id}' not found.",
        )
    for field, value in vaccination_update.model_dump(exclude_unset=True).items():
        setattr(vaccination, field, value)
    try:
        db.commit()
        db.refresh(vaccination)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vaccination type with this name already exists.",
        )
    return vaccination


@router.delete(
    "/{vaccination_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a vaccination type",
    description="Delete a vaccination type. Fails with 409 if it has administration records.",
)
def delete_vaccination(vaccination_id: str, db: Session = Depends(get_db)) -> None:
    """Remove a Vaccination catalogue entry. Returns 204 on success."""
    vaccination = db.query(Vaccination).filter(Vaccination.id == vaccination_id).first()
    if vaccination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vaccination '{vaccination_id}' not found.",
        )
    try:
        db.delete(vaccination)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete vaccination type: it has associated administration records.",
        )
