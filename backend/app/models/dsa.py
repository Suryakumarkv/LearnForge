"""Java DSA canonical problem, source sheet mapping, and attempt models."""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class DSAProblem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Canonical deduplicated DSA problem record (keyed by LeetCode slug where available)."""

    __tablename__ = "dsa_problems"
    __table_args__ = (
        UniqueConstraint("user_id", "canonical_slug", name="uq_dsa_user_canonical_slug"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    canonical_slug: Mapped[str] = mapped_column(String(180), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    leetcode_number: Mapped[Optional[int]] = mapped_column(Integer, index=True, nullable=True)
    leetcode_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    needs_url_verification: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), index=True, nullable=False)  # Easy, Medium, Hard
    topic: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    subtopic: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    youtube_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    youtube_channel: Mapped[str] = mapped_column(String(80), default="", nullable=False)

    # User progress & notes
    status: Mapped[str] = mapped_column(String(40), default="Not Started", index=True, nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(30), default="Java", nullable=False)
    java_solution_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    time_complexity: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    space_complexity: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    confidence_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0-5
    personal_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    github_commit_ref: Mapped[str] = mapped_column(String(300), default="", nullable=False)
    last_attempted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_revision_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    source_mappings: Mapped[List["DSAProblemSourceMapping"]] = relationship(
        "DSAProblemSourceMapping",
        back_populates="problem",
        cascade="all, delete-orphan",
    )
    attempts: Mapped[List["DSAAttempt"]] = relationship(
        "DSAAttempt",
        back_populates="problem",
        order_by="DSAAttempt.created_at.desc()",
        cascade="all, delete-orphan",
    )


class DSAProblemSourceMapping(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Maps a canonical DSAProblem to Striver A2Z and/or NeetCode 150 sheets."""

    __tablename__ = "dsa_problem_source_mappings"
    __table_args__ = (
        UniqueConstraint("problem_id", "source_sheet", name="uq_dsa_problem_sheet"),
    )

    problem_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dsa_problems.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    source_sheet: Mapped[str] = mapped_column(String(40), index=True, nullable=False)  # striver_a2z, neetcode_150
    sheet_section: Mapped[str] = mapped_column(String(160), default="", nullable=False)
    sheet_step: Mapped[str] = mapped_column(String(160), default="", nullable=False)
    sheet_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_completed_in_sheet: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    problem: Mapped["DSAProblem"] = relationship("DSAProblem", back_populates="source_mappings")


class DSAAttempt(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Individual attempt log for a DSA problem."""

    __tablename__ = "dsa_attempts"

    problem_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dsa_problems.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    language: Mapped[str] = mapped_column(String(30), default="Java", nullable=False)
    outcome: Mapped[str] = mapped_column(String(40), nullable=False)  # Attempted, Solved, Re-solved
    time_taken_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    time_complexity: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    space_complexity: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    solution_explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    code_snippet: Mapped[str] = mapped_column(Text, default="", nullable=False)
    confidence_score: Mapped[int] = mapped_column(Integer, default=3, nullable=False)

    problem: Mapped["DSAProblem"] = relationship("DSAProblem", back_populates="attempts")
