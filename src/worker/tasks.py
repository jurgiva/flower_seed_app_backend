# import Celelry app


from sqlalchemy.exc import OperationalError

# Import  repositry and service for business logic
from db.repository import SeedPriceRepository

from core.logger_config import get_logger
logger = get_logger(__name__)

# impoer db session
from db.session import SessionLocal

# impoert servive whit bussines logic
from services.seed_price_service import SeedPriceService
from worker.queue.broker import celery_app


@celery_app.task(
        bind=True,
        name="process_seed_price",
        autoretry_for=(OperationalError, ConnectionError, TimeoutError),  # Retry on database operational errors
        retry_backoff=True,  # Enable exponential backoff for retries
        retry_backoff_max=300,  # Maximum backoff time in seconds
        retry_jitter=True,  # Add jitter to retry delays to avoid thundering herd
        max_retries=8,  # Maximum number of retries
        default_retry_delay=60,  # Initial retry delay in seconds
        acks_late=True,  # Acknowledge the task only after successful execution
        reject_on_worker_lost=True,  # Ensure task is retried if worker is lost during processing
        )
       

def process_seed_price(self,seed_price_id: str) -> None:
    logger.info(f"Worker started processing seed price %s", seed_price_id)
    logger.debug(f"Worker processing seed price %s with task id %s, retry count %s",
                 seed_price_id,
                 self.request.id,
                 self.request.retries)
    
    # Create a new database session for this task
    db = SessionLocal()
    logger.debug(f"Database session created for processing seed price %s", seed_price_id)

    # Create repository and service once so they are available in try/except blocks
    repository = SeedPriceRepository(db)
    service = SeedPriceService(repository)

    try:
        logger.debug(f"Marking seed price %s as processing", seed_price_id)
        # Mark the record as processing at the start of the task
        service.mark_processing(seed_price_id)

        logger.debug(f"Calling service to process seed price %s", seed_price_id)
    # Call the service method to process the seed price
        service.process_seed_price(seed_price_id)

        logger.info(f"Worker finished processing seed price %s", seed_price_id)

    except (OperationalError, ConnectionError, TimeoutError) as exc:
        # Rollback the session in case of a database error
        db.rollback()
        logger.exception(f"Temporary error processing seed price %s: %s", seed_price_id, str(exc))

        # Mark the record as retrying with the error message and current retry count
        service.mark_retrying(seed_price_id=seed_price_id, 
                              error_message=str(exc), 
                              retry_count=self.request.retries + 1,)
        
        # Retry the task with exponential backoff
        raise 
        
    except Exception as exc:
        # Rollback the session in case of any other error
        db.rollback()
        logger.exception(f"Worker failed processing seed price %s: %s", seed_price_id, str(exc))
        # Mark the record as failed with the error message and current retry count
        service.mark_failed(seed_price_id=seed_price_id, 
                            error_message=str(exc), 
                            retry_count=self.request.retries,)
        
        # Re-raise so Celery marks tasks as failed
        raise
    
    finally:
        # Close the database session
        db.close()
        logger.debug(f"Database session closed for processing seed price %s", seed_price_id)