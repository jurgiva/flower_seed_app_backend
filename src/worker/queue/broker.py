# Celery is used for background task processing
from celery import Celery

# Import Redis URL from settings
from core.config import settings

# Create a Celery application
celery_app = Celery("flower_seed_app_worker", broker=settings.redis_url, backend=settings.redis_url)

# Optional Celery configuration
celery_app.conf.update(
    # Use JSON when sending task data
    task_serializer="json",
    # Accept only JSON content
    accept_content=["json"],
    # Save results in JSON format
    result_serializer="json",
    # UTC is used for the backend system
    timezone="UTC",
    # Enable UTC timezone support
    enable_utc=True,
)
