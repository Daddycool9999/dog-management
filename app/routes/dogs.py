"""
CRUD route handlers for the Dog resource.

SCRUM-101: Implements GET (list + detail), POST, PATCH, DELETE for /api/v1/dogs.
Error handling:
  - 404 when the requested dog or its owner does not exist.
  - 409 on duplicate microchip_number.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dog import Dog
from app.models.owner import Owner
from app.schemas.dog import DogCreate, DogResponse, DogUpdate

router = APIRouter(prefix="/dogs", tags=["Dogs"])


def _assert_owner_exists(owner_id: str, db: Session) -> None:
    """Raise 404 if the referenced owner does not exist."""
    if db.query(Owner).filter(Owner.id == owner_id).first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Owner '{owner_id}' not found.",
        )


@router.get(
    "/",
    response_model=List[DogResponse],
    summary="List all dogs",
    description="Return a paginated list of all dogs. Filter by owner_id query param.",
)
def list_dogs(
    skip: int = 0,
    limit: int = 100,
    owner_id: str = None,
    db: Session = Depends(get_db),
) -> List[Dog]:
    """Retrieve dogs with optional owner filter and pagination."""
    query = db.query(Dog)
    if owner_id:
        query = query.filter(Dog.owner_id == owner_id)
    return query.offset(skip).limit(limit).all()


@router.post(
    "/",
    response_model=DogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a dog",
    description="Register a new dog under an existing owner.",
)
def create_dog(dog_in: DogCreate, db: Session = Depends(get_db)) -> Dog:
    """Create and persist a new Dog record."""
    _assert_owner_exists(dog_in.owner_id, db)
    db_dog = Dog(**dog_in.model_dump())
    db.add(db_dog)
    try:
        db.commit()
        db.refresh(db_dog)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A dog with this microchip number already exists.",
        )
    return db_dog


@router.get(
    "/{dog_id}",
    response_model=DogResponse,
    summary="Get a dog",
)
def get_dog(dog_id: str, db: Session = Depends(get_db)) -> Dog:
    """Fetch one Dog or raise 404."""
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if dog is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dog '{dog_id}' not found.",
        )
    return dog


@router.patch(
    "/{dog_id}",
    response_model=DogResponse,
    summary="Update a dog",
    description="Partially update a dog. Only supplied fields are changed.",
)
def update_dog(dog_id: str, dog_update: DogUpdate, db: Session = Depends(get_db)) -> Dog:
    """Apply a partial update to an existing Dog record."""
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if dog is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dog '{dog_id}' not found.",
        )
    update_data = dog_update.model_dump(exclude_unset=True)
    if "owner_id" in update_data:
        _assert_owner_exists(update_data["owner_id"], db)
    for field, value in update_data.items():
        setattr(dog, field, value)
    try:
        db.commit()
        db.refresh(dog)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A dog with this microchip number already exists.",
        )
    return dog


@router.delete(
    "/{dog_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a dog",
    description="Delete a dog and all its vaccination records (CASCADE).",
)
def delete_dog(dog_id: str, db: Session = Depends(get_db)) -> None:
    """Remove a Dog record. Returns 204 on success."""
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if dog is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dog '{dog_id}' not found.",
        )
    db.delete(dog)
    db.commit()
