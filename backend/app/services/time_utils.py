"""Shared user-timezone date resolution helpers delegating reads to UserRepository."""

import uuid
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository


def get_user_timezone_name(db: Session, user_id: uuid.UUID) -> str:
    """Resolve the user's configured IANA timezone name (default Asia/Kolkata)."""
    user = UserRepository(db).get_by_id(user_id)
    return (
        user.preferences.timezone
        if user and user.preferences and user.preferences.timezone
        else "Asia/Kolkata"
    )


def utc_to_user_local_date(dt: datetime, tz_name: str = "Asia/Kolkata") -> date:
    """Convert a UTC (or naive UTC) datetime into a calendar date in tz_name."""
    aware = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt
    try:
        return aware.astimezone(ZoneInfo(tz_name)).date()
    except Exception:
        return aware.date()


def get_user_local_date(db: Session, user_id: uuid.UUID) -> date:
    """Resolve today's calendar date in the user's configured timezone (default Asia/Kolkata)."""
    tz_name = get_user_timezone_name(db, user_id)
    try:
        return datetime.now(ZoneInfo(tz_name)).date()
    except Exception:
        return date.today()
