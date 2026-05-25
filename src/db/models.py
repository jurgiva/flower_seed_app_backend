# For unique ID generation
import uuid

# Timestamp for retry and processing lifecycle fields
from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Integer, Numeric, String, Text

# Mapped and mapped_column define how class attributes map to database columns
from sqlalchemy.orm import Mapped, mapped_column

# Import the base class for models
from db.base import Base


# This class represents the "seed_prices" database table and inherits from Base
class SeedPrice(Base):
    __tablename__ = "seed_prices"

    __table_args__ = (
        CheckConstraint("price > 0", name="ck_seed_prices_price_positive"),
        CheckConstraint(
            "package_size_grams > 0",
            name="ck_seed_prices_package_size_positive",
        ),
        CheckConstraint(
            "char_length(currency) = 3",
            name="ck_seed_prices_currency_length",
        ),
        CheckConstraint(
            "status IN ('queued', 'processing', 'done', 'retrying', 'failed', 'enqueue_failed')",
            name="ck_seed_prices_status_allowed",
        ),
    )

    # Define the columns of the table and their types

    # Unique ID for each record, stored as a string in the database.
    # default=lambda: str(uuid.uuid4()) generates a new UUID for each new record.
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))

    # Flower name, stored as a string
    flower_name: Mapped[str] = mapped_column(String(length=120), nullable=False)

    # Brand name, stored as a string
    brand: Mapped[str] = mapped_column(String(length=100), nullable=False)

    # Package size in grams, stored as a decimal
    package_size_grams: Mapped[Decimal] = mapped_column(
        Numeric(precision=10, scale=2), nullable=False
    )

    # Shop name, stored as a string
    shop_name: Mapped[str] = mapped_column(String(length=100), nullable=False)

    # Original price entered by the user, stored as a decimal
    price: Mapped[Decimal] = mapped_column(Numeric(precision=10, scale=2), nullable=False)

    # Currency like USD, EUR, stored as a string
    currency: Mapped[str] = mapped_column(String(length=3), nullable=False)

    # Calculated by worker, example: normalized_price = price / package_size_grams
    # It can be empty at first, so nullable=True
    normalized_price: Mapped[Decimal | None] = mapped_column(
        Numeric(precision=10, scale=2), nullable=True
    )

    # This field will be added after worker processing
    # Example values: "budget-friendly", "mid-range", "premium"
    price_category: Mapped[str | None] = mapped_column(String(length=50), nullable=True)

    # This field represents current processing lifecycle state
    # Suggested values: queued, processing, done, failed, retrying, enqueue_failed
    status: Mapped[str | None] = mapped_column(String(length=30), nullable=False, default="queued")

    # Stores the latest worker/enqueue error for easier debugging and recovery.
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Number of times Celery retries this record.
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # When the record was queued for background processing.
    queued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # When processing completed successfully.
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Last time a worker attempted to process this record.
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
