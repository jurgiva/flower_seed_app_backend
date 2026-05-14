# import timestamp helpers for handling created_at and updated_at fields in the database
from datetime import datetime, UTC 

# import Session for database interactions

from sqlalchemy.orm import Session 

# import the SeedPrice model to perform database operations on the seed_prices table
from db.models import SeedPrice

# import pydantic schema for data validation
from schemas.seed_price import SeedPriceCreate

class SeedPriceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_seed_price(self, payload: SeedPriceCreate) -> SeedPrice:
        # Create a new SeedPrice instance using the validated data from the schema
        seed_price_db = SeedPrice(
            flower_name=payload.flower_name,
            brand=payload.brand,
            package_size_grams=payload.package_size_grams,
            shop_name=payload.shop_name,
            price=payload.price,
            currency=payload.currency,
            #status="queued",  # Set initial status to "queued"
            #error_message=None,  # No error message at creation
        )
        # Add the new record to the database session and commit it to save in the database
        self.db.add(seed_price_db)
        self.db.commit()
        self.db.refresh(seed_price_db)  # Refresh to get the generated ID and other fields
        return seed_price_db
