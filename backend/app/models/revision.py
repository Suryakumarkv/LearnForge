"""Spaced repetition revision schedule model."""

import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class RevisionSchedule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Spaced repetition tracking for completed AI topics and solved DSA problems."""

    __tablename__ = "revision_schedules"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    item_type: Mapped[str] = mapped_column(String(20), index=True, nullable=False)  # topic, dsa
    topic_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("topics.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )
    dsa_problem_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dsa_problems.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    stage_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0->1d, 1->3d, 2->7d, 3->14d, 4->30d
    interval_days: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    due_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    last_reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_rating: Mapped[str] = mapped_column(String(20), default="Pending", nullable=False)  # Easy, Moderate, Difficult, Pending
    status: Mapped[str] = mapped_column(String(30), default="Due", index=True, nullable=False)  # Due, Upcoming, Mastered, Weak
    review_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    success_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
