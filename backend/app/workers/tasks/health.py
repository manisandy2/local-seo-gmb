import logging

from app.workers.celery_app import celery_app


logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.health.ping",
)
def ping():
    logger.info("Celery health task started")

    result = {
        "status": "success",
        "message": "Celery worker is running",
    }

    logger.info("Celery health task completed")

    return result
