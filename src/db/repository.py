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
            status="queued",  # Set initial status to "queued"
            error_message=None,  # No error message at creation
        )
        # Add the new record to the database session and commit it to save in the database
        self.db.add(seed_price_db)
        self.db.commit()
        self.db.refresh(seed_price_db)  # Refresh to get the generated ID and other fields
        return seed_price_db
    

    # Return all seed price records from the database, this can be used for listing all entries in the API
    def return_all(self) -> list[SeedPrice]:
        return self.db.query(SeedPrice).all()

    # Get a specific seed price record by its ID, this can be used for retrieving details of a specific entry in the API
    def get_by_id(self, seed_price_id: str) -> SeedPrice | None:
        return self.db.query(SeedPrice).filter(SeedPrice.id == seed_price_id).first()
    
    # Save the updated seed price record to the database, this can be used for updating an entry in the API
    def save_update(self, seed_price: SeedPrice) -> SeedPrice:
        self.db.commit()
        self.db.refresh(seed_price)
        return seed_price
    


    # mark a seed price record as processing, this can be used to update the status when a worker starts processing the record
    def mark_processing(self, seed_price: SeedPrice) -> SeedPrice:
        seed_price.status = "processing"
        seed_price.last_attempt_at= datetime.now(UTC)
        seed_price.error_message= None
    
        self.db.commit()
        self.db.refresh(seed_price)
        return seed_price
    
    # mark as retrying after a temprary failure
    def mark_retrying(self, seed_price: SeedPrice, error_message: str, retry_count: int) -> SeedPrice:
        seed_price.status = "retrying"
        seed_price.error_message = error_message
        seed_price.retry_count = retry_count
        seed_price.last_attempt_at= datetime.now(UTC)
    
        self.db.commit()
        self.db.refresh(seed_price)
        return seed_price
    
    # mark as failed after a permanent failure
    def mark_failed(self, seed_price: SeedPrice, error_message: str, retry_count: int) -> SeedPrice:
        seed_price.status = "failed"
        seed_price.error_message = error_message
        seed_price.retry_count = retry_count
        seed_price.last_attempt_at= datetime.now(UTC)
    
        self.db.commit()
        self.db.refresh(seed_price)
        return seed_price
    
    # mark as enqueue_failed if there was an error when adding to Celery queue
    def mark_enqueue_failed(self, seed_price: SeedPrice, error_message: str) -> SeedPrice:
        seed_price.status = "enqueue_failed"
        seed_price.error_message = error_message
        seed_price.last_attempt_at= datetime.now(UTC)
    
        self.db.commit()
        self.db.refresh(seed_price)
        return seed_price

    # Update the seed price record with processed results, 
    # this can be used to save the results calculated by the worker and mark the record as done
    def update_processed_result(
        self, 
        seed_price: SeedPrice, 
        normalized_price: float,
        price_category: str,
        status: str) -> SeedPrice:
        # Update the seed price record with the calculated normalized price, price category, and update the status to "done"
        seed_price.normalized_price = normalized_price
        seed_price.price_category = price_category
        seed_price.status = status
        seed_price.error_message = None
        seed_price.processed_at = datetime.now(UTC)

        # save the changes to the database
        self.db.commit()
        self.db.refresh(seed_price)
        
        return seed_price
    
    def delete(self, seed_price: SeedPrice) -> None:
        self.db.delete(seed_price)
        self.db.commit()



        