# Repository is used for database operations related to seed prices

from datetime import UTC, datetime

from core.logger_config import get_logger
from db.repository import SeedPriceRepository

# Pydantic schema used when creating a new seed price entry
from schemas.seed_price import SeedPriceCreate

# Helper functions containing pricing rules
from services.pricing import calculate_normalized_price, get_price_category

logger = get_logger(__name__)


# Service layer contains the main application logic.
# Routes call the service, service then calls repository


class SeedPriceService:
    def __init__(self, repository: SeedPriceRepository) -> None:
        self.repository = repository

    # Create a new seed price record
    logger.info("Creating a new seed price entry")

    def create(self, payload: SeedPriceCreate):
        # Save the new seed price entry in the database
        seed_price = self.repository.create_seed_price(payload)
        logger.info("Created seed price %s", seed_price.id)

        # import Celery task to process the seed price asynchronously
        from worker.tasks import process_seed_price

        try:
            # Call the Celery task asynchronously
            logger.debug("Sending seed price %s for processing", seed_price.id)
            process_seed_price.apply_async(
                args=[seed_price.id],
                retry=True,  # Enable retry on failure
                retry_policy={
                    "max_retries": 5,  # Maximum number of retries
                    "interval_start": 0,  # Initial retry delay in seconds
                    "interval_step": 1,  # Incremental delay before retrying
                    "interval_max": 60,  # Maximum retry delay in seconds
                },
            )
            logger.info("Queued seed price %s for processing", seed_price.id)

        except Exception as exc:
            logger.exception(
                "Failed to enqueue seed price %s for processing: %s", seed_price.id, str(exc)
            )
            self.mark_enqueue_failed(seed_price.id, str(exc))
            raise exc

        return seed_price

    def return_all(self):
        # This method can be implemented to return a list of all seed price entries
        return self.repository.return_all()

    def get_by_id(self, seed_price_id: str):
        # This method can be implemented to return a specific seed price entry by its ID
        return self.repository.get_by_id(seed_price_id)

    def save_seed_price_update(self, seed_price_id: str, payload: SeedPriceCreate):
        logger.debug("Updating seed price %s with payload %s", seed_price_id, payload.model_dump())

        seed_price = self.repository.get_by_id(seed_price_id)
        if seed_price is None:
            logger.warning("Seed price with id %s not found for update", seed_price_id)
            return None

        for key, value in payload.model_dump().items():
            logger.debug("setting seed price %s with payload %s=%s", seed_price_id, key, value)
            setattr(seed_price, key, value)

        seed_price.normalized_price = None
        seed_price.price_category = None
        seed_price.status = "queued"
        seed_price.error_message = None
        seed_price.retry_count = 0
        seed_price.queued_at = datetime.now(UTC)
        seed_price.processed_at = None
        seed_price.last_attempt_at = None

        updated_seed_price = self.repository.save_update(seed_price)
        logger.info("Updated seed price %s", updated_seed_price.id)

        from worker.tasks import process_seed_price

        try:
            logger.debug("Sending updated seed price %s for processing", updated_seed_price.id)
            process_seed_price.apply_async(args=[updated_seed_price.id])
            logger.info("Queued updated seed price %s for processing", updated_seed_price.id)

        except Exception as exc:
            logger.exception(
                "Failed to queue updated seed price %s: %s",
                updated_seed_price.id,
                str(exc),
            )
            self.mark_enqueue_failed(updated_seed_price.id, str(exc))
            raise

        return updated_seed_price

    def delete(self, seed_price_id: str) -> bool:
        seed_price = self.repository.get_by_id(seed_price_id)
        if seed_price is None:
            return False

        self.repository.delete(seed_price)
        return True

    def mark_processing(self, seed_price_id: str):
        # This method can be implemented to mark a seed price entry as processing
        seed_price = self.repository.get_by_id(seed_price_id)
        if seed_price is None:
            return None
        return self.repository.mark_processing(seed_price)

    # Mark record as retrying after a temporary failure
    def mark_retrying(self, seed_price_id: str, error_message: str, retry_count: int):
        seed_price = self.repository.get_by_id(seed_price_id)
        if seed_price is None:
            return None
        return self.repository.mark_retrying(seed_price, error_message, retry_count)

    # Mark record as failed after a permanent failure
    def mark_failed(self, seed_price_id: str, error_message: str, retry_count: int):
        seed_price = self.repository.get_by_id(seed_price_id)
        if seed_price is None:
            return None
        return self.repository.mark_failed(seed_price, error_message, retry_count)

    # Mark record as enqueue_failed if there was an error when adding to Celery queue
    def mark_enqueue_failed(self, seed_price_id: str, error_message: str):
        seed_price = self.repository.get_by_id(seed_price_id)
        if seed_price is None:
            return None
        return self.repository.mark_enqueue_failed(seed_price, error_message)

    # Process the seed price entry in the background, this will be called from the worker
    def process_seed_price(self, seed_price_id: str):
        logger.info("Processing seed price %s", seed_price_id)

        seed_price = self.repository.get_by_id(seed_price_id)
        if seed_price is None:
            return None

        logger.debug(
            "Processing %s: price=%s, grams=%s",
            seed_price_id,
            seed_price.price,
            seed_price.package_size_grams,
        )

        # Apply business rule: normalized_price = price/package_size_grams
        normalized_price = calculate_normalized_price(
            price=seed_price.price, package_size_grams=seed_price.package_size_grams
        )

        logger.debug(
            "Calculated normalized price %s for seed price %s", normalized_price, seed_price_id
        )

        # Convert normalized price to price category: budget-friendly, mid-range, premium
        price_category = get_price_category(normalized_price)

        # Save processed values back to the database and update status to "done"
        updated_seed_price = self.repository.update_processed_result(
            seed_price=seed_price,
            normalized_price=normalized_price,
            price_category=price_category,
            status="done",
        )

        logger.info(
            "Finished processing seed price %s, normalized price: %s, category: %s",
            seed_price_id,
            normalized_price,
            price_category,
        )

        return updated_seed_price
