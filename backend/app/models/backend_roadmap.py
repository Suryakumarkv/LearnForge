"""6-Month Backend Engineering Roadmap & Daily Deliverables models."""

import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class BackendPlanConfig(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Per-user active week & daily time budget configuration for the 6-Month Backend Roadmap."""

    __tablename__ = "backend_plan_configs"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    current_week: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    daily_backend_minutes: Mapped[int] = mapped_column(Integer, default=90, nullable=False)
    daily_dsa_minutes: Mapped[int] = mapped_column(Integer, default=45, nullable=False)
    daily_project_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    daily_revision_minutes: Mapped[int] = mapped_column(Integer, default=15, nullable=False)


class BackendMilestone(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """One of the 30 interactive monthly milestones (5 per month across 6 months)."""

    __tablename__ = "backend_milestones"
    __table_args__ = (
        UniqueConstraint("user_id", "order_index", name="uq_backend_milestone_user_order"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    month_number: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    month_title: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class BackendSkillProgress(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Completion state for Skill Map items (12 pillars), Week items (Weeks 1-24), and Target Standards."""

    __tablename__ = "backend_skill_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "item_key", name="uq_backend_skill_user_key"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    section_type: Mapped[str] = mapped_column(
        String(40), index=True, nullable=False
    )  # skill_pillar, week_topic, standard
    section_key: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    item_key: Mapped[str] = mapped_column(String(140), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class DailyDeliverable(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Actionable daily engineering deliverable linked to the 6-Month Backend Roadmap."""

    __tablename__ = "daily_deliverables"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    deliverable_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    week_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    month_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    track: Mapped[str] = mapped_column(
        String(30), default="backend", index=True, nullable=False
    )  # backend, dsa, project, revision
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    acceptance_criteria: Mapped[str] = mapped_column(Text, default="", nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    actual_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    proof_note: Mapped[str] = mapped_column(Text, default="", nullable=False)
    github_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
