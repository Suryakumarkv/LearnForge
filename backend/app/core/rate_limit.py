"""Redis-backed (with in-memory fallback) request rate limiter."""

from fastapi import Request

from app.core.config import get_settings
from app.core.redis_client import cache


def check_rate_limit(request: Request) -> tuple[bool, int]:
    """Return (allowed, limit_per_minute) for the current request bucket."""
    settings = get_settings()
    if not settings.rate_limit_enabled:
        return True, 0

    path = request.url.path
    if path in {"/health", "/ready", "/api/health"} or path.startswith("/docs") or path.startswith("/openapi"):
        return True, 0

    forwarded = request.headers.get("x-forwarded-for", "")
    client_ip = (
        forwarded.split(",")[0].strip()
        if forwarded
        else (request.client.host if request.client else "unknown")
    )

    if path.startswith("/api/auth/") or path == "/api/github/webhook":
        bucket = "auth"
        limit = settings.rate_limit_auth_per_minute
    else:
        bucket = "api"
        limit = settings.rate_limit_api_per_minute

    key = f"rl:{bucket}:{client_ip}"
    count = cache.incr_with_window(key, window_seconds=60)
    return count <= limit, limit
