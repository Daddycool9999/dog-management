"""
CRUD route handlers for the DogVaccination resource (administration records).

SCRUM-101: Implements GET (list + detail), POST, PATCH, DELETE for
/api/v1/dog-vaccinations. Validates that the referenced dog, vaccination type,
and vet all exist before creating or updating a record.

Error handling:
  - 404 when the record or any referenced entity does not exist.
  - 409 on DB constraint violations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dog import Dog
from app.models.dog_vaccination import DogVaccination
from app.models.vaccination import Vaccination
from app.models.vet import Vet
from app.schemas.dog_vaccination import (
    DogVaccinationCreate,
    DogVaccinationResponse,
    DogVaccinationUpdate,
)

router = APIRouter(prefix="/dog-vaccinations", tags=["Dog Vaccinations"])


def _assert_fk_entities_exist(
    dog_id: Optional[str],
    vaccination_id: Optional[str],
    vet_id: Optional[str],
    db: Session,
) -> None:
    """Raise 404 if any of the referenced FK entities do not exist."""
    if dog_id and db.query(Dog).filter(Dog.id == dog_id).first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dog '{dog_id}' not found.",
        )
    if (
        vaccination_id
        and db.query(Vaccination).filter(Vaccination.id == vaccination_id).first() is None
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vaccination '{vaccination_id}' not found.",
        )
    if vet_id and db.query(Vet).filter(Vet.id == vet_id).first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vet '{vet_id}' not found.",
        )


@router.get(
    "/",
    response_model=List[DogVaccinationResponse],
    summary="List vaccination records",
    description="List all dog vaccination records. Filter by dog_id query param.",
)
def list_dog_vaccinations(
    skip: int = 0,
    limit: int = 100,
    dog_id: Optional[str] = None,
    db: Session = Depends(get_db),
) -> List[DogVaccination]:
    """Retrieve vaccination administration records with optional dog filter."""
    query = db.query(DogVaccination)
    if dog_id:
        query = query.filter(DogVaccination.dog_id == dog_id)
    return query.offset(skip).limit(limit).all()


@router.post(
    "/",
    response_model=DogVaccinationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record a vaccination",
    description="Record a new vaccination administration event for a dog.",
)
def create_dog_vaccination(
    dv_in: DogVaccinationCreate, db: Session = Depends(get_db)
) -> DogVaccination:
    """Create and persist a new DogVaccination record."""
    _assert_fk_entities_exist(dv_in.dog_id, dv_in.vaccination_id, dv_in.vet_id, db)
    db_dv = DogVaccination(**dv_in.model_dump())
    db.add(db_dv)
    try:
        db.commit()
        db.refresh(db_dv)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create vaccination record due to a constraint violation.",
        )
    return db_dv


@router.get(
    "/{dv_id}",
    response_model=DogVaccinationResponse,
    summary="Get a vaccination record",
)
def get_dog_vaccination(dv_id: str, db: Session = Depends(get_db)) -> DogVaccination:
    """Fetch one DogVaccination record or raise 404."""
    dv = db.query(DogVaccination).filter(DogVaccination.id == dv_id).first()
    if dv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vaccination record '{dv_id}' not found.",
        )
    return dv


@router.patch(
    "/{dv_id}",
    response_model=DogVaccinationResponse,
    summary="Update a vaccination record",
    description="Partially update a vaccination record. Only supplied fields are changed.",
)
def update_dog_vaccination(
    dv_id: str,
    dv_update: DogVaccinationUpdate,
    db: Session = Depends(get_db),
) -> DogVaccination:
    """Apply a partial update to a DogVaccination record."""
    dv = db.query(DogVaccination).filter(DogVaccination.id == dv_id).first()
    if dv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vaccination record '{dv_id}' not found.",
        )
    update_data = dv_update.model_dump(exclude_unset=True)
    _assert_fk_entities_exist(None, None, update_data.get("vet_id"), db)
    for field, value in update_data.items():
        setattr(dv, field, value)
    try:
        db.commit()
        db.refresh(dv)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not update vaccination record due to a constraint violation.",
        )
    return dv


@router.delete(
    "/{dv_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a vaccination record",
)
def delete_dog_vaccination(dv_id: str, db: Session = Depends(get_db)) -> None:
    """Remove a DogVaccination record. Returns 204 on success."""
    dv = db.query(DogVaccination).filter(DogVaccination.id == dv_id).first()
    if dv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vaccination record '{dv_id}' not found.",
        )
    db.delete(dv)
    db.commit()
