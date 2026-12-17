"""Daily planner, tasks, and study timer session models."""

import uuid
from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class DailyPlan(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Per-user daily study plan for a specific calendar date."""

    __tablename__ = "daily_plans"
    __table_args__ = (
        UniqueConstraint("user_id", "plan_date", name="uq_daily_plan_user_date"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    plan_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    target_minutes: Mapped[int] = mapped_column(Integer, default=180, nullable=False)
    ai_minutes_planned: Mapped[int] = mapped_column(Integer, default=90, nullable=False)
    dsa_minutes_planned: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    project_minutes_planned: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    tasks: Mapped[List["DailyTask"]] = relationship(
        "DailyTask",
        back_populates="daily_plan",
        order_by="DailyTask.order_index",
        cascade="all, delete-orphan",
    )


class DailyTask(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Individual scheduled task inside a DailyPlan."""

    __tablename__ = "daily_tasks"

    daily_plan_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("daily_plans.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(40), index=True, nullable=False)  # ai, ai_practice, dsa, project, revision, checklist
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    scheduled_time: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    actual_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    rolled_over_from: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    related_topic_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="SET NULL"),
        nullable=True,
    )
    related_dsa_problem_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dsa_problems.id", ondelete="SET NULL"),
        nullable=True,
    )
    related_project_task_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("project_tasks.id", ondelete="SET NULL"),
        nullable=True,
    )
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    daily_plan: Mapped["DailyPlan"] = relationship("DailyPlan", back_populates="tasks")


class StudySession(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Logged or active study timer session."""

    __tablename__ = "study_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(40), index=True, nullable=False)  # ai, dsa, project, revision
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    topic_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="SET NULL"),
        nullable=True,
    )
    dsa_problem_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dsa_problems.id", ondelete="SET NULL"),
        nullable=True,
    )
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
