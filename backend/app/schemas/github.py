"""Pydantic schemas for GitHub OAuth, repositories, events, commits, and heatmaps."""

import uuid
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class GitHubConnectUrlResponse(BaseModel):
    oauth_configured: bool
    authorize_url: Optional[str] = None
    redirect_uri: str
    setup_instructions: str = ""


class GitHubCallbackRequest(BaseModel):
    code: str = Field(min_length=1)
    state: Optional[str] = None


class GitHubAccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    github_user_id: str
    username: str
    avatar_url: str
    profile_url: str
    scopes: str
    last_synced_at: Optional[datetime]


class GitHubRepositoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    github_repo_id: str
    name: str
    full_name: str
    html_url: str
    description: str
    primary_language: str
    is_private: bool
    is_tracked: bool
    linked_project_id: Optional[uuid.UUID]
    last_pushed_at: Optional[datetime]


class GitHubRepositoryUpdateRequest(BaseModel):
    is_tracked: Optional[bool] = None
    linked_project_id: Optional[uuid.UUID] = None


class GitHubCommitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    sha: str
    repo_full_name: str
    message: str
    commit_url: str
    committed_at: datetime
    linked_project_id: Optional[uuid.UUID]
    linked_daily_task_id: Optional[uuid.UUID]


class GitHubEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_event_id: str
    event_type: str
    repo_full_name: str
    commit_count: int
    occurred_at: datetime
    linked_project_id: Optional[uuid.UUID]
    linked_daily_task_id: Optional[uuid.UUID]


class GitHubManualActivityRequest(BaseModel):
    repo_full_name: str = Field(min_length=3, max_length=240)
    commit_message: str = Field(min_length=2, max_length=500)
    commit_sha: Optional[str] = None
    commit_url: str = ""
    linked_project_id: Optional[uuid.UUID] = None
    linked_daily_task_id: Optional[uuid.UUID] = None


class GitHubLinkRequest(BaseModel):
    linked_project_id: Optional[uuid.UUID] = None
    linked_daily_task_id: Optional[uuid.UUID] = None


class HeatmapCell(BaseModel):
    date: date
    count: int


class WeeklyCommitPoint(BaseModel):
    week_start: date
    commits: int
    push_events: int


class GitHubActivityResponse(BaseModel):
    connected: bool
    account: Optional[GitHubAccountResponse] = None
    oauth_configured: bool
    total_commits: int
    commits_today: int
    push_events_count: int
    tracked_repos_count: int
    pushed_today: bool
    last_push_at: Optional[datetime] = None
    heatmap: List[HeatmapCell]
    weekly_stats: List[WeeklyCommitPoint]
    recent_events: List[GitHubEventResponse]
    recent_commits: List[GitHubCommitResponse]
