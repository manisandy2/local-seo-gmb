from celery import Celery
from celery.signals import setup_logging

from app.core.config import settings
from app.core.logging_config import configure_logging


configure_logging()


@setup_logging.connect
def setup_celery_logging(**kwargs):
    configure_logging()


celery_app = Celery(
    "localseo_ai",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks.health"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    broker_connection_retry_on_startup=True,
    worker_hijack_root_logger=False,
    worker_redirect_stdouts=True,
    worker_redirect_stdouts_level="INFO",
)
