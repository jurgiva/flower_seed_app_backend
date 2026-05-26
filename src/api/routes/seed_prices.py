# For unique ID generation and handling
from uuid import UUID

# APIRouter for defining API routes and HTTPException for error handling,
# Depends for dependency injection
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

# Importing the SeedPrice model for database operations
from db.repository import SeedPriceRepository  # Importing the database session dependency
from db.session import get_db  # Importing the database session dependency

# Import request and response schemas for seed price operations
from schemas.seed_price import SeedPriceCreate, SeedPriceRead
from services.seed_price_service import SeedPriceService

# Creating an instance of APIRouter to define routes related to seed prices
router = APIRouter()


# POST /seed-prices endpoint to create a new seed price entry
@router.post("", response_model=SeedPriceRead, status_code=201)
def create_seed_price(payload: SeedPriceCreate, db: Session = Depends(get_db)) -> SeedPriceRead:
    repository = SeedPriceRepository(db)
    service = SeedPriceService(repository)
    return service.create(payload)


# This function will handle the logic to create a new seed price entry in the database


@router.get("", response_model=list[SeedPriceRead])
def return_all_seed_prices(db: Session = Depends(get_db)) -> list[SeedPriceRead]:
    service = SeedPriceService(SeedPriceRepository(db))
    return service.return_all()


@router.get("/{seed_price_id}", response_model=SeedPriceRead)
def get_seed_price(seed_price_id: UUID, db: Session = Depends(get_db)) -> SeedPriceRead:
    service = SeedPriceService(SeedPriceRepository(db))
    seed_price = service.get_by_id(str(seed_price_id))
    if not seed_price:
        raise HTTPException(status_code=404, detail="Seed price not found")
    return seed_price


@router.put("/{seed_price_id}", response_model=SeedPriceRead)
def update_seed_price(
    seed_price_id: UUID, payload: SeedPriceCreate, db: Session = Depends(get_db)
) -> SeedPriceRead:
    service = SeedPriceService(SeedPriceRepository(db))
    seed_price = service.save_seed_price_update(str(seed_price_id), payload)
    if not seed_price:
        raise HTTPException(status_code=404, detail="Seed price not found")

    return seed_price


@router.delete("/{seed_price_id}", status_code=204)
def delete_seed_price(seed_price_id: UUID, db: Session = Depends(get_db)):
    service = SeedPriceService(SeedPriceRepository(db))
    deleted = service.delete(str(seed_price_id))
    if not deleted:
        raise HTTPException(status_code=404, detail="Seed price not found")
