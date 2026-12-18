"""Structured JSON application logging with sensitive credential redaction."""

import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict

_REDACT_PATTERNS = [
    (re.compile(r"(Bearer\s+)[A-Za-z0-9\-_\.=]+", re.IGNORECASE), r"\1[REDACTED]"),
    (re.compile(r"(gh[pou]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)"), "[REDACTED_GH_TOKEN]"),
    (re.compile(r"(postgresql(?:\+\w+)?://[^:\s]+:)([^@\s]+)(@)", re.IGNORECASE), r"\1[REDACTED]\3"),
    (re.compile(r"(rediss?://[^:\s]*:)([^@\s]+)(@)", re.IGNORECASE), r"\1[REDACTED]\3"),
    (
        re.compile(
            r"((?:password|secret|access_token|refresh_token|client_secret|webhook_secret)\s*[=:]\s*['\"]?)([^\s,'\"&}]+)",
            re.IGNORECASE,
        ),
        r"\1[REDACTED]",
    ),
]


def redact_sensitive(text: str) -> str:
    """Scrub tokens, secrets, and DB passwords from log messages and tracebacks."""
    cleaned = text
    for pattern, repl in _REDACT_PATTERNS:
        cleaned = pattern.sub(repl, cleaned)
    return cleaned


class SensitiveDataFilter(logging.Filter):
    """Filter ensuring secrets do not enter application logs."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_sensitive(record.msg)
        if record.args:
            if isinstance(record.args, tuple):
                record.args = tuple(
                    redact_sensitive(a) if isinstance(a, str) else a for a in record.args
                )
            elif isinstance(record.args, dict):
                record.args = {
                    k: redact_sensitive(v) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
        return True


class StructuredFormatter(logging.Formatter):
    """Formats log records as structured JSON lines for production observability."""

    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_sensitive(record.getMessage()),
        }
        if hasattr(record, "request_id"):
            payload["request_id"] = record.request_id
        if hasattr(record, "user_id"):
            payload["user_id"] = record.user_id
        if record.exc_info:
            payload["exception"] = redact_sensitive(self.formatException(record.exc_info))
        return json.dumps(payload, default=str)


def setup_logging(debug: bool = False) -> None:
    """Configure root logger with structured formatting and secret redaction."""
    root = logging.getLogger()
    root.setLevel(logging.DEBUG if debug else logging.INFO)

    for handler in list(root.handlers):
        root.removeHandler(handler)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredFormatter())
    handler.addFilter(SensitiveDataFilter())
    root.addHandler(handler)

    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a module-scoped logger."""
    return logging.getLogger(name)
