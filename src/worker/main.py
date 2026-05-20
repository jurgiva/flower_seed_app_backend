# import Celelry app
from worker.queue.broker import celery_app

# This makes Celelry app visible when running:
__all__ = ["celery_app"]