"""LearnForge FastAPI application entrypoint."""

from contextlib import asynccontextmanager
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routers import (
    analytics,
    auth,
    daily_plans,
    dashboard,
    dsa,
    github,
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
from app.core.database import Base, engine
from app.core.logging import get_logger, setup_logging
import app.models  # noqa: F401

settings = get_settings()
setup_logging(debug=settings.debug)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database metadata on startup in development if needed."""
    logger.info("Starting LearnForge API")
    Base.metadata.create_all(bind=engine)
    yield
    logger.info("Shutting down LearnForge API")


app = FastAPI(
    title="LearnForge API",
    description="Personal AI Engineering + Java DSA Learning Management Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id_and_log(request: Request, call_next):
    request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error."},
    )


@app.get("/api/health", tags=["Health"])
def health_check():
    """Health check endpoint."""
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment}


app.include_router(auth.router)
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
