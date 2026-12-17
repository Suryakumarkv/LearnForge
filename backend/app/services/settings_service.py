"""Settings & user preferences personalization service."""

import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.user import User, UserPreferences
from app.schemas.auth import UserResponse
from app.schemas.projects_analytics import SettingsUpdateRequest


class SettingsService:
    """Updates learning schedule, career preferences, and onboarding state."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_settings(self, user_id: uuid.UUID) -> UserResponse:
        user = self.db.scalar(
            select(User).options(joinedload(User.preferences)).where(User.id == user_id)
        )
        if user is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return UserResponse.model_validate(user)

    def update_settings(
        self, user_id: uuid.UUID, payload: SettingsUpdateRequest
    ) -> UserResponse:
        user = self.db.scalar(
            select(User).options(joinedload(User.preferences)).where(User.id == user_id)
        )
        if user is None:
            raise HTTPException(status_code=404, detail="User not found.")

        if payload.full_name is not None:
            user.full_name = payload.full_name.strip()
        if payload.onboarding_completed is not None:
            user.onboarding_completed = payload.onboarding_completed

        prefs = user.preferences
        if prefs is None:
            prefs = UserPreferences(user_id=user.id)
            self.db.add(prefs)
            self.db.flush()

        pref_fields = (
            "primary_career_goal",
            "secondary_career_goal",
            "active_domain_slug",
            "dsa_language",
            "ai_language",
            "backend_framework",
            "skill_levels",
            "daily_study_minutes",
            "ai_allocation_minutes",
            "dsa_allocation_minutes",
            "project_revision_minutes",
            "work_schedule_start",
            "work_schedule_end",
            "preferred_study_slots",
            "timezone",
            "roadmap_duration_months",
            "target_completion_date",
            "weekly_study_goal_hours",
            "daily_dsa_problem_target",
            "dsa_difficulty_preference",
            "reminder_frequency",
            "theme_mode",
        )
        for field in pref_fields:
            val = getattr(payload, field)
            if val is not None:
                setattr(prefs, field, val)

        self.db.commit()
        return self.get_settings(user_id)
