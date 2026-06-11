from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analyze, crop, extract_pdf, fertilizer, health, reports, rotation, soil_health
from app.config import PROJECT_ROOT, get_settings
from app.middleware.security_middleware import (
    SecurityHeadersMiddleware,
    CSRFProtectionMiddleware,
    SimpleRateLimitMiddleware
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    data_dir = PROJECT_ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="CSIP API",
        description="AI-powered agricultural decision-support platform.",
        version="1.0.0",
        lifespan=lifespan,
    )
    # Add security middlewares
    app.add_middleware(SecurityHeadersMiddleware)
    # app.add_middleware(CSRFProtectionMiddleware, safe_methods=["GET", "HEAD", "OPTIONS"])
    app.add_middleware(SimpleRateLimitMiddleware)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    prefix = "/api/v1"
    app.include_router(health.router, prefix=prefix)
    app.include_router(crop.router, prefix=prefix)
    app.include_router(fertilizer.router, prefix=prefix)
    app.include_router(soil_health.router, prefix=prefix)
    app.include_router(rotation.router, prefix=prefix)
    app.include_router(analyze.router, prefix=prefix)
    app.include_router(extract_pdf.router, prefix=prefix)
    app.include_router(reports.router, prefix=prefix)
    return app


app = create_app()
