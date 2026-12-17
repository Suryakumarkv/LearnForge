"""Pydantic schemas for Projects, Dashboard Overview, Analytics, and Settings."""

import uuid
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProjectMilestoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    due_date: Optional[date]
    is_completed: bool
    order_index: int


class ProjectTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    description: str
    status: str
    priority: str
    order_index: int


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    phase_id: Optional[uuid.UUID]
    domain_slug: str = "ai-engineering"
    title: str
    description: str
    tech_stack: List[str]
    github_repo_url: str
    demo_url: str
    documentation: str
    start_date: Optional[date]
    target_completion_date: Optional[date]
    status: str
    order_index: int
    progress_percentage: float
    milestones: List[ProjectMilestoneResponse] = []
    tasks: List[ProjectTaskResponse] = []


class ProjectCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = ""
    tech_stack: List[str] = []
    phase_id: Optional[uuid.UUID] = None
    domain_slug: str = "ai-engineering"
    github_repo_url: str = ""
    demo_url: str = ""
    status: str = Field(
        default="Backlog",
        pattern="^(Backlog|To Do|In Progress|Testing|Completed)$",
    )


class ProjectUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    tech_stack: Optional[List[str]] = None
    github_repo_url: Optional[str] = None
    demo_url: Optional[str] = None
    documentation: Optional[str] = None
    start_date: Optional[date] = None
    target_completion_date: Optional[date] = None
    status: Optional[str] = Field(
        default=None,
        pattern="^(Backlog|To Do|In Progress|Testing|Completed)$",
    )


class ProjectTaskCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=220)
    description: str = ""
    status: str = Field(
        default="To Do",
        pattern="^(Backlog|To Do|In Progress|Testing|Completed)$",
    )
    priority: str = Field(default="Medium", pattern="^(Low|Medium|High)$")


class ProjectTaskUpdateRequest(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = Field(
        default=None,
        pattern="^(Backlog|To Do|In Progress|Testing|Completed)$",
    )
    priority: Optional[str] = None


class ProjectMilestoneCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    due_date: Optional[date] = None


class ProjectMilestoneUpdateRequest(BaseModel):
    is_completed: Optional[bool] = None
    title: Optional[str] = None


class DashboardStatsResponse(BaseModel):
    overall_progress: float
    ai_engineering_progress: float
    java_dsa_progress: float
    problems_solved: int
    problems_remaining: int
    total_study_hours: float
    current_streak_days: int
    github_contributions: int
    github_pushed_today: bool
    projects_completed: int
    total_projects: int


class WeeklyHourPoint(BaseModel):
    week_start: str
    ai_hours: float
    dsa_hours: float
    project_hours: float
    total_hours: float


class MonthlyActivityPoint(BaseModel):
    month: str
    study_hours: float
    problems_solved: int
    commits: int


class WeeklyDSAPoint(BaseModel):
    week_start: str
    solved: int


class HeatmapDay(BaseModel):
    date: str
    activity_score: int
    study_minutes: int
    problems_solved: int
    commits: int


class TopicStrengthItem(BaseModel):
    topic: str
    solved: int
    total: int
    percentage: float


class PhaseCompletionItem(BaseModel):
    phase_number: int
    title: str
    completed: int
    total: int
    percentage: float


class AnalyticsResponse(BaseModel):
    range_days: int
    total_learning_hours: float
    weekly_learning_hours: float
    monthly_learning_hours: float
    ai_completion_percentage: float
    dsa_completion_percentage: float
    problems_solved: int
    easy_solved: int
    medium_solved: int
    hard_solved: int
    github_commits: int
    github_push_events: int
    projects_completed: int
    revision_success_rate: float
    daily_streak: int
    consistency_score: float
    study_distribution: List[Dict[str, Any]]
    weekly_study_hours: List[WeeklyHourPoint]
    monthly_activity: List[MonthlyActivityPoint]
    dsa_weekly_trend: List[WeeklyDSAPoint]
    activity_heatmap: List[HeatmapDay]
    roadmap_completion: List[PhaseCompletionItem]
    topic_strengths: List[TopicStrengthItem]


class SettingsUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    primary_career_goal: Optional[str] = None
    secondary_career_goal: Optional[str] = None
    active_domain_slug: Optional[str] = None
    dsa_language: Optional[str] = None
    ai_language: Optional[str] = None
    backend_framework: Optional[str] = None
    skill_levels: Optional[Dict[str, str]] = None
    daily_study_minutes: Optional[int] = Field(default=None, ge=30, le=720)
    ai_allocation_minutes: Optional[int] = Field(default=None, ge=0, le=720)
    dsa_allocation_minutes: Optional[int] = Field(default=None, ge=0, le=720)
    project_revision_minutes: Optional[int] = Field(default=None, ge=0, le=720)
    work_schedule_start: Optional[str] = None
    work_schedule_end: Optional[str] = None
    preferred_study_slots: Optional[List[Dict[str, Any]]] = None
    timezone: Optional[str] = None
    roadmap_duration_months: Optional[int] = Field(default=None, ge=1, le=24)
    target_completion_date: Optional[date] = None
    weekly_study_goal_hours: Optional[int] = Field(default=None, ge=1, le=100)
    daily_dsa_problem_target: Optional[int] = Field(default=None, ge=1, le=20)
    dsa_difficulty_preference: Optional[str] = None
    reminder_frequency: Optional[str] = None
    theme_mode: Optional[str] = Field(default=None, pattern="^(dark|light)$")
    onboarding_completed: Optional[bool] = None
