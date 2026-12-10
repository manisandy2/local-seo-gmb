from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    description="Multi-tenant Local SEO and Google Business Profile management API.",
    version="1.0.0",
)

app.include_router(
    api_router,
    prefix=settings.api_v1_prefix,
)


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to LocalSEO AI API",
        "docs": "/docs",
        "health": f"{settings.api_v1_prefix}/health",
    }
