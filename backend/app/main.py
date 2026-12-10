import logging
from uuid import uuid4

from fastapi import FastAPI, Request

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.error_handlers import register_exception_handlers
from app.core.logging_config import configure_logging


configure_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    description="Multi-tenant Local SEO and Google Business Profile management API.",
    version="1.0.0",
)

register_exception_handlers(app)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid4())
    request.state.request_id = request_id

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id

    return response


app.include_router(
    api_router,
    prefix=settings.api_v1_prefix,
)

logger.info("FastAPI application initialized")


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to LocalSEO AI API",
        "docs": "/docs",
        "health": f"{settings.api_v1_prefix}/health",
    }
