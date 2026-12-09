import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.core.config import settings
from app.api.routes_health import router as health_router
from app.api.routes_brands import router as brands_router
from app.api.routes_campaigns import router as campaigns_router
from app.api.routes_export import router as export_router
from app.api.routes_generation import router as generation_router
from app.api.routes_publish import router as publish_router
from app.api.routes_posts import router as posts_router
from app.api.routes_dataset import router as dataset_router

logger = logging.getLogger("deepdraft")

app = FastAPI(title="DeepDraft API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(OperationalError)
async def operational_error_handler(
    request: Request, exc: OperationalError
) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={
            "detail": {
                "code": "database_unavailable",
                "message": "Database is not reachable. Is PostgreSQL running?",
            }
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.exception("Unhandled server error", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={
            "detail": {
                "code": "internal_error",
                "message": "Unexpected server error. Check the backend logs.",
            }
        },
    )

app.include_router(health_router, prefix="/api")
app.include_router(brands_router, prefix="/api")
app.include_router(campaigns_router, prefix="/api")
app.include_router(generation_router, prefix="/api")
app.include_router(export_router, prefix="/api")
app.include_router(publish_router, prefix="/api")
app.include_router(posts_router, prefix="/api")
app.include_router(dataset_router, prefix="/api")
