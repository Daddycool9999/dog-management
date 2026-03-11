"""
CRUD route handlers for the Owner resource.

SCRUM-101: Implements GET (list + detail), POST, PATCH, DELETE for /api/v1/owners.
Error handling:
  - 404 when the requested owner does not exist.
  - 409 when a unique-constraint violation occurs (duplicate email).
  - 409 when attempting to delete an owner who still has dogs (FK RESTRICT).
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.owner import Owner
from app.schemas.owner import OwnerCreate, OwnerResponse, OwnerUpdate

router = APIRouter(prefix="/owners", tags=["Owners"])


@router.get(
    "/",
    response_model=List[OwnerResponse],
    summary="List all owners",
    description="Return a paginated list of all dog owners.",
)
def list_owners(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> List[Owner]:
    """Retrieve owners with optional pagination via `skip` and `limit`."""
    return db.query(Owner).offset(skip).limit(limit).all()


@router.post(
    "/",
    response_model=OwnerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an owner",
    description="Register a new dog owner. Email must be unique.",
)
def create_owner(owner_in: OwnerCreate, db: Session = Depends(get_db)) -> Owner:
    """Create and persist a new Owner record."""
    db_owner = Owner(**owner_in.model_dump())
    db.add(db_owner)
    try:
        db.commit()
        db.refresh(db_owner)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An owner with this email already exists.",
        )
    return db_owner


@router.get(
    "/{owner_id}",
    response_model=OwnerResponse,
    summary="Get an owner",
    description="Retrieve a single owner by their UUID.",
)
def get_owner(owner_id: str, db: Session = Depends(get_db)) -> Owner:
    """Fetch one Owner or raise 404."""
    owner = db.query(Owner).filter(Owner.id == owner_id).first()
    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Owner '{owner_id}' not found.",
        )
    return owner


@router.patch(
    "/{owner_id}",
    response_model=OwnerResponse,
    summary="Update an owner",
    description="Partially update an owner. Only supplied fields are changed.",
)
def update_owner(
    owner_id: str,
    owner_update: OwnerUpdate,
    db: Session = Depends(get_db),
) -> Owner:
    """Apply a partial update to an existing Owner record."""
    owner = db.query(Owner).filter(Owner.id == owner_id).first()
    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Owner '{owner_id}' not found.",
        )
    for field, value in owner_update.model_dump(exclude_unset=True).items():
        setattr(owner, field, value)
    try:
        db.commit()
        db.refresh(owner)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An owner with this email already exists.",
        )
    return owner


@router.delete(
    "/{owner_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an owner",
    description="Delete an owner. Fails with 409 if the owner still has dogs.",
)
def delete_owner(owner_id: str, db: Session = Depends(get_db)) -> None:
    """Remove an Owner record. Returns 204 on success."""
    owner = db.query(Owner).filter(Owner.id == owner_id).first()
    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Owner '{owner_id}' not found.",
        )
    try:
        db.delete(owner)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete owner: one or more dogs are still assigned to them.",
        )
