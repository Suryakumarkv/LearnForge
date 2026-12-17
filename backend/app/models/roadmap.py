"""Roadmap hierarchy models: Roadmap -> Phase -> Module -> Topic -> Subtopic."""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class Roadmap(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Top-level learning roadmap owned by a user."""

    __tablename__ = "roadmaps"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    domain_slug: Mapped[str] = mapped_column(
        String(80), default="ai-engineering", index=True, nullable=False
    )
    target_role: Mapped[str] = mapped_column(
        String(120), default="AI Engineer / Generative AI Engineer", nullable=False
    )
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    duration_months: Mapped[int] = mapped_column(Integer, default=6, nullable=False)

    phases: Mapped[List["RoadmapPhase"]] = relationship(
        "RoadmapPhase",
        back_populates="roadmap",
        order_by="RoadmapPhase.phase_number",
        cascade="all, delete-orphan",
    )


class RoadmapPhase(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Phase within a roadmap (e.g. Phase 1..7)."""

    __tablename__ = "roadmap_phases"

    roadmap_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roadmaps.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    phase_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    project_assignment: Mapped[str] = mapped_column(Text, default="", nullable=False)

    roadmap: Mapped["Roadmap"] = relationship("Roadmap", back_populates="phases")
    modules: Mapped[List["Module"]] = relationship(
        "Module",
        back_populates="phase",
        order_by="Module.order_index",
        cascade="all, delete-orphan",
    )
    topics: Mapped[List["Topic"]] = relationship(
        "Topic",
        back_populates="phase",
        order_by="Topic.order_index",
        cascade="all, delete-orphan",
    )


class Module(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Logical module inside a roadmap phase."""

    __tablename__ = "modules"

    phase_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roadmap_phases.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    phase: Mapped["RoadmapPhase"] = relationship("RoadmapPhase", back_populates="modules")
    topics: Mapped[List["Topic"]] = relationship(
        "Topic",
        back_populates="module",
        order_by="Topic.order_index",
        cascade="all, delete-orphan",
    )


class Topic(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Granular learning topic with status, time tracking, and resources."""

    __tablename__ = "topics"

    phase_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roadmap_phases.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    module_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("modules.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(40), default="Beginner", nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    prerequisites: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    practice_tasks: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    project_assignment: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="Not Started", index=True, nullable=False)
    actual_minutes_spent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    personal_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    revision_status: Mapped[str] = mapped_column(String(40), default="None", nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    phase: Mapped["RoadmapPhase"] = relationship("RoadmapPhase", back_populates="topics")
    module: Mapped["Module"] = relationship("Module", back_populates="topics")
    subtopics: Mapped[List["Subtopic"]] = relationship(
        "Subtopic",
        back_populates="topic",
        order_by="Subtopic.order_index",
        cascade="all, delete-orphan",
    )


class Subtopic(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Actionable subtopic inside a Topic."""

    __tablename__ = "subtopics"

    topic_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    is_completed: Mapped[bool] = mapped_column(default=False, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    topic: Mapped["Topic"] = relationship("Topic", back_populates="subtopics")
