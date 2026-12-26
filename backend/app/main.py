"""LearnForge FastAPI application entrypoint with readiness probes and security middleware."""

from contextlib import asynccontextmanager
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routers import (
    ai_learning,
    analytics,
    auth,
    backend_roadmap,
    company_leetcode,
    daily_plans,
    dashboard,
    dsa,
    github,
    internal,
    job_tracker,
    notifications,
    phases,
    projects,
    resources,
    revisions,
    roadmaps,
    settings as settings_router,
    study_sessions,
    topics,
)
from app.core.config import get_settings
from app.core.database import Base, check_database_connection, engine
from app.core.exceptions import register_exception_handlers
from app.core.logging import get_logger, setup_logging
from app.core.rate_limit import check_rate_limit
from app.core.redis_client import cache
import app.models  # noqa: F401

settings = get_settings()
setup_logging(debug=settings.debug)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Validate production config, initialize non-production schema, and handle clean shutdown."""
    logger.info("Starting LearnForge API (environment=%s)", settings.environment)
    warnings = settings.validate_production_config()
    for warning in warnings:
        logger.warning("Production config warning: %s", warning)

    if not settings.is_production or settings.normalized_database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()
    logger.info("Shutting down LearnForge API")


app = FastAPI(
    title="LearnForge API",
    description="Personal AI Engineering + Java DSA Learning Management Platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if not settings.is_production or settings.debug else None,
    redoc_url="/redoc" if not settings.is_production or settings.debug else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.effective_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With", "X-Cron-Secret"],
)


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())

    allowed, limit = check_rate_limit(request)
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Please wait before retrying."},
            headers={
                "Retry-After": "60",
                "X-RateLimit-Limit": str(limit),
                "X-Request-ID": request_id,
            },
        )

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if settings.is_production:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


register_exception_handlers(app)


@app.get("/health", tags=["Health"])
def liveness_check():
    """Application liveness check for container and Render health monitors."""
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment}


@app.get("/ready", tags=["Health"])
def readiness_check():
    """Dependency readiness check verifying database connectivity and cache state."""
    db_ok, db_latency_ms = check_database_connection()
    redis_ok, redis_state = cache.ping()

    payload = {
        "status": "ready" if db_ok else "unavailable",
        "database": {"status": "ok" if db_ok else "error", "latency_ms": db_latency_ms},
        "redis": {"status": redis_state, "connected": redis_ok},
    }
    if not db_ok:
        return JSONResponse(status_code=503, content=payload)
    return payload


@app.get("/api/health", tags=["Health"])
def health_check():
    """Backwards-compatible API health check endpoint."""
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment}


app.include_router(auth.router)
app.include_router(backend_roadmap.router)
app.include_router(roadmaps.router)
app.include_router(phases.router)
app.include_router(topics.router)
app.include_router(resources.router)
app.include_router(dsa.router)
app.include_router(daily_plans.router)
app.include_router(study_sessions.router)
app.include_router(revisions.router)
app.include_router(notifications.router)
app.include_router(github.router)
app.include_router(projects.router)
app.include_router(dashboard.router)
app.include_router(analytics.router)
app.include_router(settings_router.router)
app.include_router(internal.router)
app.include_router(job_tracker.router)
app.include_router(ai_learning.router)
app.include_router(company_leetcode.router)
