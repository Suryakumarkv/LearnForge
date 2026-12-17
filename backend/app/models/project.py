"""Project tracker models: Project, ProjectMilestone, ProjectTask."""

import uuid
from datetime import date
from typing import List, Optional

from sqlalchemy import Date, ForeignKey, Integer, JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class Project(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Practical AI Engineering / Backend project tracked with milestones and Kanban tasks."""

    __tablename__ = "projects"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    phase_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roadmap_phases.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    domain_slug: Mapped[str] = mapped_column(
        String(80), default="ai-engineering", index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    tech_stack: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    github_repo_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    demo_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    documentation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    target_completion_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="Backlog", index=True, nullable=False)  # Backlog, To Do, In Progress, Testing, Completed
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    milestones: Mapped[List["ProjectMilestone"]] = relationship(
        "ProjectMilestone",
        back_populates="project",
        order_by="ProjectMilestone.order_index",
        cascade="all, delete-orphan",
    )
    tasks: Mapped[List["ProjectTask"]] = relationship(
        "ProjectTask",
        back_populates="project",
        order_by="ProjectTask.order_index",
        cascade="all, delete-orphan",
    )


class ProjectMilestone(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Project milestone checkpoint."""

    __tablename__ = "project_milestones"

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_completed: Mapped[bool] = mapped_column(default=False, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="milestones")


class ProjectTask(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Kanban task inside a Project."""

    __tablename__ = "project_tasks"

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="Backlog", index=True, nullable=False)  # Backlog, To Do, In Progress, Testing, Completed
    priority: Mapped[str] = mapped_column(String(20), default="Medium", nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="tasks")
