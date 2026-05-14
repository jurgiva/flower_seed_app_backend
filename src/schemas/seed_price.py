# UUID is used fro unique id generation and handling
from uuid import UUID
# Datetime is used for timestamping retry and processing lifecycle fields
from datetime import datetime

# Pydantic helps validate request data and format response data
from pydantic import BaseModel, Field

# Tihs shecma is used when user sends data to POST/seed-prices
class SeedPriceCreate(BaseModel):
    # Flower name must be between 1 and 100 characters 
    flower_name: str = Field(..., max_length=120, description="Name of the flower")

    # Brand name must be between 1 and 100 characters
    brand: str = Field(..., max_length=100, description="Brand of the seed")

    # Package size in grams must be more than 0
    package_size_grams: float = Field(..., gt=0, description="Package size in grams")

    # shop name must be between 1 and 100 characters
    shop_name: str = Field(..., max_length=100, description="Name of the shop")

    # Price must be more than 0
    price: float = Field(..., gt=0, description="Original price entered by the user")

    # Currency must be a 3-letter code (e.g., USD, EUR)
    currency: str = Field(..., max_length=10, description="Currency like USD, EUR")

class SeedPriceRead(BaseModel): # This schema is used when API returns data back to the user

    id: UUID # Unique identifier for the seed price entry

# Raw data fields for the seed price entry

    flower_name: str # Name of the flower

    brand: str # Brand of the seed

    package_size_grams: float # Package size in grams

    shop_name: str # Name of the shop

    price: float # Original price entered by the user

    currency: str # Currency like USD, EUR
