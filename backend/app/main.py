from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes_health import router as health_router
from app.api.routes_brands import router as brands_router
from app.api.routes_campaigns import router as campaigns_router
from app.api.routes_export import router as export_router
from app.api.routes_generation import router as generation_router
from app.api.routes_publish import router as publish_router
from app.api.routes_posts import router as posts_router
from app.api.routes_dataset import router as dataset_router

app = FastAPI(title="DeepDraft API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(brands_router, prefix="/api")
app.include_router(campaigns_router, prefix="/api")
app.include_router(generation_router, prefix="/api")
app.include_router(export_router, prefix="/api")
app.include_router(publish_router, prefix="/api")
app.include_router(posts_router, prefix="/api")
app.include_router(dataset_router, prefix="/api")
