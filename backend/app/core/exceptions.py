"""Cross-Cutting Concerns: Unified domain exceptions and FastAPI exception handlers."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.logging import get_logger

logger = get_logger(__name__)


class DomainError(Exception):
    """Base domain-layer exception cleanly mapped to HTTP responses."""

    status_code: int = 400

    def __init__(self, detail: str, status_code: int = 400) -> None:
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)


class ResourceNotFoundError(DomainError):
    """Raised when a requested domain aggregate does not exist or belongs to another user."""

    def __init__(self, detail: str = "Requested resource not found.") -> None:
        super().__init__(detail=detail, status_code=404)


class ConflictStateError(DomainError):
    """Raised on conflicting state transitions or unique entity duplicates."""

    def __init__(self, detail: str = "Conflicting resource state.") -> None:
        super().__init__(detail=detail, status_code=409)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach centralized cross-cutting exception handlers to the FastAPI app."""

    @app.exception_handler(DomainError)
    async def domain_error_handler(_request: Request, exc: DomainError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, _exc: Exception):
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error."},
        )
