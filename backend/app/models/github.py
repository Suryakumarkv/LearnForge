"""GitHub OAuth account, tracked repositories, push events, and commit history models."""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class GitHubAccount(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Connected GitHub account (access token stays server-side only)."""

    __tablename__ = "github_accounts"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    github_user_id: Mapped[str] = mapped_column(String(64), nullable=False)
    username: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    avatar_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    profile_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    access_token_encrypted: Mapped[str] = mapped_column(Text, default="", nullable=False)
    scopes: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    last_synced_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    repositories: Mapped[List["GitHubRepository"]] = relationship(
        "GitHubRepository",
        back_populates="account",
        cascade="all, delete-orphan",
    )


class GitHubRepository(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """GitHub repository tracked for commits and project progress."""

    __tablename__ = "github_repositories"
    __table_args__ = (
        UniqueConstraint("account_id", "full_name", name="uq_github_repo_account_name"),
    )

    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("github_accounts.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    github_repo_id: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    full_name: Mapped[str] = mapped_column(String(240), nullable=False)
    html_url: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    primary_language: Mapped[str] = mapped_column(String(60), default="", nullable=False)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_tracked: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    linked_project_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
    )
    last_pushed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    account: Mapped["GitHubAccount"] = relationship("GitHubAccount", back_populates="repositories")


class GitHubEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Recorded GitHub push or activity event."""

    __tablename__ = "github_events"
    __table_args__ = (
        UniqueConstraint("user_id", "external_event_id", name="uq_github_event_user_ext"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    repository_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("github_repositories.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    external_event_id: Mapped[str] = mapped_column(String(120), nullable=False)
    event_type: Mapped[str] = mapped_column(String(60), default="PushEvent", nullable=False)
    repo_full_name: Mapped[str] = mapped_column(String(240), nullable=False)
    commit_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    linked_project_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
    )
    linked_daily_task_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("daily_tasks.id", ondelete="SET NULL"),
        nullable=True,
    )


class GitHubCommit(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Commit recorded from GitHub push/sync or manual linking."""

    __tablename__ = "github_commits"
    __table_args__ = (
        UniqueConstraint("user_id", "sha", name="uq_github_commit_user_sha"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    repository_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("github_repositories.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    event_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("github_events.id", ondelete="SET NULL"),
        nullable=True,
    )
    sha: Mapped[str] = mapped_column(String(64), nullable=False)
    repo_full_name: Mapped[str] = mapped_column(String(240), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    commit_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    committed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    linked_project_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
    )
    linked_daily_task_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("daily_tasks.id", ondelete="SET NULL"),
        nullable=True,
    )
