# UUID is used for unique ID generation and handling
# Datetime is used for timestamping retry and processing lifecycle fields
from datetime import datetime

# Decimal is used for package size, price, and normalized price precision
from decimal import Decimal
from uuid import UUID

# Pydantic helps validate request data and format response data
from pydantic import BaseModel, Field


# This schema is used when a user sends data to POST /seed-prices
class SeedPriceCreate(BaseModel):
    # Flower name must be between 1 and 100 characters
    flower_name: str = Field(..., max_length=120, description="Name of the flower")

    # Brand name must be between 1 and 100 characters
    brand: str = Field(..., max_length=100, description="Brand of the seed")

    # Package size in grams must be more than 0
    package_size_grams: Decimal = Field(..., gt=0, description="Package size in grams")

    # Shop name must be between 1 and 100 characters
    shop_name: str = Field(..., max_length=100, description="Name of the shop")

    # Price must be more than 0
    price: Decimal = Field(..., gt=0, description="Original price entered by the user")

    # Currency must be a 3-letter code (e.g., USD, EUR)
    currency: str = Field(
        ..., min_length=3, max_length=3, description="ISO currency code, e.g. EUR"
    )


class SeedPriceRead(BaseModel):  # This schema is used when API returns data back to the user
    id: UUID  # Unique identifier for the seed price entry

    # Raw data fields for the seed price entry

    flower_name: str  # Name of the flower

    brand: str  # Brand of the seed

    package_size_grams: Decimal  # Package size in grams

    shop_name: str  # Name of the shop

    price: Decimal  # Original price entered by the user

    currency: str  # ISO currency code, e.g. EUR

    # These fields are filled after background processing
    # Calculated by worker, example: normalized_price = price / package_size_grams
    normalized_price: Decimal | None

    # Added after worker processing; example values: "budget-friendly", "mid-range", "premium"

    price_category: str | None

    # Current processing lifecycle state: queued, processing, done, failed, retrying, enqueue_failed
    status: str | None  #

    # Stores the latest worker/enqueue error for easier debugging and recovery.
    error_message: str | None

    # Number of times Celery retries this record.
    retry_count: int

    # When the record was queued for background processing.
    queued_at: datetime | None

    # When processing completed successfully.
    processed_at: datetime | None

    # Last time a worker attempted to process this record.
    last_attempt_at: datetime | None
