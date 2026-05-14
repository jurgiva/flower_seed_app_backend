# for unique id generation
import uuid

# Timestamp for retry/ processing  lifecycle fields
from datetime import datetime   

# SQLAlchemy imports
from sqlalchemy import DateTime, String, Float, Integer, Text

# Mapped and mapped_column are used to define how class attributes map to database colums
from sqlalchemy.orm import Mapped, mapped_column

# Import the base class for models
from db.base import Base

# This class represeting data base clled "seed-prices" and inheriting from Base
class SeedPrice(Base):
    __tablename__ = "seed_prices"

    # Define the columns of the table and their types

    # Unique id for each record,
    # It stored as a string in the database,
    # default=lamda: str(uuid.uuid4()) generates a new UUID for each new record
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Flower name, stored as  string
    flower_name: Mapped[str] = mapped_column(String(length=120), nullable=False)

    # Brand name, stored as a string
    brand: Mapped[str] = mapped_column(String(length=100), nullable=False)

    # Package size in grams, stored as a float
    package_size_grams: Mapped[float] = mapped_column(Float, nullable=False)

    # Shop name, stored as a string
    shop_name: Mapped[str] = mapped_column(String(length=100), nullable=False)

    # Original price entered by the user, stored as a float
    price: Mapped[float] = mapped_column(Float, nullable=False)

    # Currency like USD, EUR, stored as a string
    currency: Mapped[str] = mapped_column(String(length=10), nullable=False)
   
    # Calculated by worker, example: normalized_price = price / package_size_grams
    # It can be empty at first, so nullable=True
   #normalized_price: Mapped[float | None] = mapped_column(Float, nullable=True)

    # This field will be added after worker processing
    # Example values" "budget-friendy", "mid-range", "premium"
    #price_category: Mapped[str | None] = mapped_column(String(length=50), nullable=True)

    # This field represents current processing lifecycle state
    # Suggested values: queued, processing, done, failed, retrying, enqueue_failed
    #status: Mapped[str | None] = mapped_column(String(length=30), nullable=False, default="queued")

    # Stores the latest worker/enqueue error for easiear debugging and recovery.
    #error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    #  Number of times Celelry retries this record.
    #retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # When the record was queued for backgruond processing.
    #queued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # When processing completed seccssfully
    #processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Last time a worker attempted to process this record.
    #last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
