"""Shared user-timezone date resolution helpers delegating reads to UserRepository."""

import uuid
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository


def get_user_local_date(db: Session, user_id: uuid.UUID) -> date:
    """Resolve today's calendar date in the user's configured timezone (default Asia/Kolkata)."""
    user = UserRepository(db).get_by_id(user_id)
    tz_name = (
        user.preferences.timezone
        if user and user.preferences and user.preferences.timezone
        else "Asia/Kolkata"
    )
    try:
        return datetime.now(ZoneInfo(tz_name)).date()
    except Exception:
        return date.today()
