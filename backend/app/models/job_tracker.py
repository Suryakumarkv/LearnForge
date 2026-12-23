"""Separate Job Tracker domain models: Companies, Applications, Status History, Interviews, and Prep Resources."""

import uuid
from datetime import date, datetime
from typing import List, Optional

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
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class Company(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Target company tracked in the user's job search."""

    __tablename__ = "jt_companies"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_jt_company_user_name"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    careers_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    website_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    industry: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    location: Mapped[str] = mapped_column(String(160), default="", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    applications: Mapped[List["JobApplication"]] = relationship(
        "JobApplication",
        back_populates="company",
        cascade="all, delete-orphan",
    )
    prep_resources: Mapped[List["CompanyPrepResource"]] = relationship(
        "CompanyPrepResource",
        back_populates="company",
        cascade="all, delete-orphan",
    )


class JobApplication(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Individual job application managed inside Job Tracker."""

    __tablename__ = "jt_job_applications"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jt_companies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    company_name: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    job_title: Mapped[str] = mapped_column(String(200), nullable=False)
    job_description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    job_posting_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    company_careers_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    location: Mapped[str] = mapped_column(String(160), default="", nullable=False)
    work_mode: Mapped[str] = mapped_column(String(40), default="Hybrid", nullable=False)
    salary_package: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    date_applied: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Applied", index=True, nullable=False)
    personal_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    company: Mapped["Company"] = relationship("Company", back_populates="applications")
    status_history: Mapped[List["ApplicationStatusHistory"]] = relationship(
        "ApplicationStatusHistory",
        back_populates="application",
        order_by="ApplicationStatusHistory.changed_at.desc()",
        cascade="all, delete-orphan",
    )
    interviews: Mapped[List["InterviewSchedule"]] = relationship(
        "InterviewSchedule",
        back_populates="application",
        order_by="InterviewSchedule.scheduled_at.asc()",
        cascade="all, delete-orphan",
    )
    prep_resources: Mapped[List["CompanyPrepResource"]] = relationship(
        "CompanyPrepResource",
        back_populates="application",
    )


class ApplicationStatusHistory(UUIDPrimaryKeyMixin, Base):
    """Audit trail of status transitions for each job application."""

    __tablename__ = "jt_application_status_history"

    application_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jt_job_applications.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    from_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    to_status: Mapped[str] = mapped_column(String(50), nullable=False)
    note: Mapped[str] = mapped_column(Text, default="", nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    application: Mapped["JobApplication"] = relationship(
        "JobApplication", back_populates="status_history"
    )


class InterviewSchedule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Scheduled interview round linked to a job application and company."""

    __tablename__ = "jt_interviews"

    application_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jt_job_applications.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jt_companies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    interview_round: Mapped[str] = mapped_column(String(120), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    meeting_link: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    preparation_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    reminder_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reminder_minutes_before: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    feedback: Mapped[str] = mapped_column(Text, default="", nullable=False)
    outcome: Mapped[str] = mapped_column(String(40), default="Scheduled", index=True, nullable=False)

    application: Mapped["JobApplication"] = relationship(
        "JobApplication", back_populates="interviews"
    )


class CompanyPrepResource(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Company- and application-specific preparation links and notes."""

    __tablename__ = "jt_company_prep_resources"

    company_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jt_companies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    application_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jt_job_applications.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    company: Mapped["Company"] = relationship("Company", back_populates="prep_resources")
    application: Mapped[Optional["JobApplication"]] = relationship(
        "JobApplication", back_populates="prep_resources"
    )
