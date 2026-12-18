"""Shared user-timezone date resolution helpers."""

import uuid
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import UserPreferences


def get_user_local_date(db: Session, user_id: uuid.UUID) -> date:
    """Resolve today's calendar date in the user's configured timezone (default Asia/Kolkata)."""
    tz_name = db.scalar(
        select(UserPreferences.timezone).where(UserPreferences.user_id == user_id)
    ) or "Asia/Kolkata"
    try:
        return datetime.now(ZoneInfo(tz_name)).date()
    except Exception:
        return date.today()
