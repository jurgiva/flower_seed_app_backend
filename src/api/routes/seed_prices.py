# for unique id generation and handling
from uuid import UUID

# APIRouter for defining API routes and HTTPException for error handling,
# Depends for dependency injection
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.session import get_db  # Importing the database session dependency

from db.models import SeedPrice  # Importing the SeedPrice model for database operations
# Import request and response schemas for seed price operations
from schemas.seed_price import SeedPriceCreate, SeedPriceRead

# Creating an instance of APIRouter to define routes related to seed prices
router = APIRouter()

# POST/seed-prices endpoint to create a new seed price entry
@router.post("", response_model=SeedPriceRead, status_code=201)

def create_seed_price(payload: SeedPriceCreate, db: Session = Depends(get_db),) -> SeedPriceRead:
    seed_price = SeedPrice(**payload.model_dump(),)
    db.add(seed_price)
    db.commit()
    db.refresh(seed_price)
    return seed_price
# This function will handle the logic to create a new seed price entry in the database

@router.get("/{seed_price_id}", response_model=SeedPriceRead)

def get_seed_price(seed_price_id: UUID, db: Session = Depends(get_db)) -> SeedPriceRead:
    seed_price = db.query(SeedPrice).filter(SeedPrice.id == str(seed_price_id)).first()
    if not seed_price:
        raise HTTPException(status_code=404, detail="Seed price not found")
    return seed_price

@router.put("/{seed_price_id}", response_model=SeedPriceRead)
def update_seed_price(seed_price_id: UUID, payload: SeedPriceCreate, db: Session = Depends(get_db)) -> SeedPriceRead:
    seed_price = db.query(SeedPrice).filter(SeedPrice.id == str(seed_price_id)).first()
    if not seed_price:
        raise HTTPException(status_code=404, detail="Seed price not found")
    
    for key, value in payload.model_dump().items():
        setattr(seed_price, key, value)
    
    db.commit()
    db.refresh(seed_price)
    return seed_price

@router.delete("/{seed_price_id}", status_code=204)
def delete_seed_price(seed_price_id: UUID, db: Session = Depends(get_db)):
    seed_price = db.query(SeedPrice).filter(SeedPrice.id == str(seed_price_id)).first()
    if not seed_price:
        raise HTTPException(status_code=404, detail="Seed price not found")
    
    db.delete(seed_price)
    db.commit()