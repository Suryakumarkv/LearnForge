"""Data access layer for User and UserPreferences."""

import uuid
from datetime import date, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.user import User, UserPreferences


class UserRepository:
    """Handles persistence operations for users and preferences."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        stmt = (
            select(User)
            .options(joinedload(User.preferences))
            .where(User.id == user_id)
        )
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> Optional[User]:
        stmt = (
            select(User)
            .options(joinedload(User.preferences))
            .where(User.email == email.lower().strip())
        )
        return self.db.scalar(stmt)

    def create_user(
        self,
        email: str,
        full_name: str,
        hashed_password: str,
        onboarding_completed: bool = False,
        demo_mode: bool = False,
    ) -> User:
        user = User(
            email=email.lower().strip(),
            full_name=full_name.strip(),
            hashed_password=hashed_password,
            onboarding_completed=onboarding_completed,
            demo_mode=demo_mode,
        )
        self.db.add(user)
        self.db.flush()

        prefs = UserPreferences(
            user_id=user.id,
            target_completion_date=date.today() + timedelta(days=180),
        )
        self.db.add(prefs)
        self.db.commit()
        self.db.refresh(user)
        return self.get_by_id(user.id)  # type: ignore[return-value]
