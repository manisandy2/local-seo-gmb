import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError

from app.core.config import settings
from app.core.redis import check_redis_connection


logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", tags=["Health"])
def health_check():
    try:
        redis_healthy = check_redis_connection()
    except RedisError:
        redis_healthy = False
        logger.exception("Redis health check failed")

    response = {
        "status": "healthy" if redis_healthy else "degraded",
        "application": settings.app_name,
        "environment": settings.environment,
        "dependencies": {
            "redis": "connected" if redis_healthy else "unavailable",
        },
    }

    if not redis_healthy:
        return JSONResponse(status_code=503, content=response)

    return response
