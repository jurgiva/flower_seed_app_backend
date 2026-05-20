# Celelry is used for background task processing
from celery import Celery 

# import Redis URL from setings
from core.config import settings

# Create a Celelty configurations
celery_app = Celery("flower_sedd_app_worker", broker=settings.redis_url, backend=settings.redis_url)

# Optional Celelry configurations
celery_app.conf.update(
    # use JSON when sending data tasks
    task_serializer="json",
    # accept only JSON content
    accept_content=["json"],
    # save results in JSON format
    result_serializer="json",
    # UTC is used for backend system
    timezone="UTC",
    # enable UTC timezone support
    enable_utc=True,)




