"""User and UserPreferences models."""

import uuid
from datetime import date
from typing import Optional

from sqlalchemy import Boolean, Date, ForeignKey, Integer, JSON, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Registered LearnForge learner account."""

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    demo_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    preferences: Mapped[Optional["UserPreferences"]] = relationship(
        "UserPreferences",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )


class UserPreferences(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Personal learning profile, schedule, and study preferences."""

    __tablename__ = "user_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    # Career & skill profile
    primary_career_goal: Mapped[str] = mapped_column(
        String(120),
        default="AI Engineer / Generative AI Engineer",
        nullable=False,
    )
    active_domain_slug: Mapped[str] = mapped_column(
        String(80),
        default="ai-engineering",
        nullable=False,
    )
    secondary_career_goal: Mapped[str] = mapped_column(
        String(120),
        default="SDE / Backend Developer",
        nullable=False,
    )
    dsa_language: Mapped[str] = mapped_column(String(40), default="Java", nullable=False)
    ai_language: Mapped[str] = mapped_column(String(40), default="Python", nullable=False)
    backend_framework: Mapped[str] = mapped_column(String(60), default="FastAPI", nullable=False)
    skill_levels: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "java": "Intermediate",
            "java_dsa": "Restarting (~130 previously solved)",
            "python": "Beginner to Intermediate",
            "fastapi": "Currently Learning",
            "spring_boot": "Intermediate",
            "machine_learning": "Beginner",
            "deep_learning": "Beginner",
            "generative_ai": "Beginner",
        },
        nullable=False,
    )

    # Schedule & allocation
    daily_study_minutes: Mapped[int] = mapped_column(Integer, default=180, nullable=False)
    ai_allocation_minutes: Mapped[int] = mapped_column(Integer, default=90, nullable=False)
    dsa_allocation_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    project_revision_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    work_schedule_start: Mapped[str] = mapped_column(String(10), default="11:00", nullable=False)
    work_schedule_end: Mapped[str] = mapped_column(String(10), default="20:00", nullable=False)
    preferred_study_slots: Mapped[list] = mapped_column(
        JSON,
        default=lambda: [
            {"label": "Morning DSA", "start": "09:15", "minutes": 60, "category": "dsa"},
            {"label": "AI Engineering", "start": "21:30", "minutes": 60, "category": "ai"},
            {"label": "AI Coding Exercises", "start": "22:30", "minutes": 30, "category": "ai_practice"},
            {"label": "Project or Revision", "start": "23:00", "minutes": 30, "category": "project_revision"},
        ],
        nullable=False,
    )
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    roadmap_duration_months: Mapped[int] = mapped_column(Integer, default=6, nullable=False)
    target_completion_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    # Goals & UI
    weekly_study_goal_hours: Mapped[int] = mapped_column(Integer, default=21, nullable=False)
    daily_dsa_problem_target: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    dsa_difficulty_preference: Mapped[str] = mapped_column(String(40), default="Balanced", nullable=False)
    reminder_frequency: Mapped[str] = mapped_column(String(40), default="daily", nullable=False)
    theme_mode: Mapped[str] = mapped_column(String(20), default="dark", nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="preferences")
