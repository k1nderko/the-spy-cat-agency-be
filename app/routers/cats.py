from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Cat
from app.schemas import CatCreate, CatUpdate, CatResponse
from app.services.breed_validator import BreedValidator

router = APIRouter(prefix="/cats", tags=["Cats"])


@router.post("/", response_model=CatResponse, status_code=status.HTTP_201_CREATED)
async def create_cat(cat: CatCreate, db: Session = Depends(get_db)):
    """Create a new spy cat"""
    is_valid = await BreedValidator.validate_breed(cat.breed)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid breed: '{cat.breed}'. Please provide a valid cat breed."
        )
    
    db_cat = Cat(**cat.model_dump())
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat


@router.get("/", response_model=List[CatResponse])
def list_cats(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all spy cats"""
    cats = db.query(Cat).offset(skip).limit(limit).all()
    return cats


@router.get("/{cat_id}", response_model=CatResponse)
def get_cat(cat_id: int, db: Session = Depends(get_db)):
    """Get a single spy cat by ID"""
    cat = db.query(Cat).filter(Cat.id == cat_id).first()
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cat with id {cat_id} not found"
        )
    return cat


@router.patch("/{cat_id}", response_model=CatResponse)
def update_cat(cat_id: int, cat_update: CatUpdate, db: Session = Depends(get_db)):
    """Update a spy cat's salary"""
    db_cat = db.query(Cat).filter(Cat.id == cat_id).first()
    if not db_cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cat with id {cat_id} not found"
        )
    
    db_cat.salary = cat_update.salary
    db.commit()
    db.refresh(db_cat)
    return db_cat


@router.delete("/{cat_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cat(cat_id: int, db: Session = Depends(get_db)):
    """Delete a spy cat from the system"""
    db_cat = db.query(Cat).filter(Cat.id == cat_id).first()
    if not db_cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cat with id {cat_id} not found"
        )
    
    if db_cat.mission:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete cat with id {cat_id} because it has an active mission"
        )
    
    db.delete(db_cat)
    db.commit()
    return None
