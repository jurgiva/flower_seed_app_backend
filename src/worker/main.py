# Import Celery app
from worker.queue.broker import celery_app

# This makes the Celery app visible when running:
__all__ = ["celery_app"]
