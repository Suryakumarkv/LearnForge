"""Pydantic schemas for Daily Planner, Study Sessions, Revisions, and Notifications."""

import uuid
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class DailyTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    daily_plan_id: uuid.UUID
    category: str
    title: str
    description: str
    scheduled_time: str
    estimated_minutes: int
    actual_minutes: int
    is_completed: bool
    completed_at: Optional[datetime]
    rolled_over_from: Optional[date]
    related_topic_id: Optional[uuid.UUID]
    related_dsa_problem_id: Optional[uuid.UUID]
    related_project_task_id: Optional[uuid.UUID]
    order_index: int


class DailyTaskCreateRequest(BaseModel):
    category: str = Field(default="ai", pattern="^(ai|ai_practice|dsa|project|revision|checklist)$")
    title: str = Field(min_length=2, max_length=255)
    description: str = ""
    scheduled_time: str = ""
    estimated_minutes: int = Field(default=30, ge=5, le=480)


class DailyTaskUpdateRequest(BaseModel):
    is_completed: Optional[bool] = None
    actual_minutes: Optional[int] = Field(default=None, ge=0, le=600)
    scheduled_time: Optional[str] = None
    estimated_minutes: Optional[int] = Field(default=None, ge=5, le=480)
    title: Optional[str] = None


class RecommendedDSAItem(BaseModel):
    id: uuid.UUID
    title: str
    topic: str
    difficulty: str
    leetcode_url: str
    youtube_url: str
    status: str
    sheets: List[str]


class RecommendedAIItem(BaseModel):
    topic_id: Optional[uuid.UUID] = None
    phase_title: str = ""
    topic_title: str = ""
    practice_task: str = ""
    udemy_url: str = ""
    youtube_url: str = ""
    docs_url: str = ""


class DailyPlanResponse(BaseModel):
    id: uuid.UUID
    plan_date: date
    target_minutes: int
    ai_minutes_planned: int
    dsa_minutes_planned: int
    project_minutes_planned: int
    notes: str
    completion_percentage: float
    completed_tasks_count: int
    total_tasks_count: int
    actual_minutes_logged: int
    tasks: List[DailyTaskResponse]
    recommended_ai: Optional[RecommendedAIItem] = None
    recommended_dsa: List[RecommendedDSAItem] = []
    recommended_project_task: str = ""


class StudySessionStartRequest(BaseModel):
    category: str = Field(default="ai", pattern="^(ai|dsa|project|revision)$")
    title: str = Field(min_length=2, max_length=255)
    topic_id: Optional[uuid.UUID] = None
    dsa_problem_id: Optional[uuid.UUID] = None


class StudySessionStopRequest(BaseModel):
    notes: str = ""
    duration_minutes_override: Optional[int] = Field(default=None, ge=1, le=600)


class StudySessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    category: str
    title: str
    started_at: datetime
    ended_at: Optional[datetime]
    duration_minutes: int
    is_active: bool
    topic_id: Optional[uuid.UUID]
    dsa_problem_id: Optional[uuid.UUID]
    notes: str


class RevisionItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    item_type: str
    topic_id: Optional[uuid.UUID]
    dsa_problem_id: Optional[uuid.UUID]
    title: str
    stage_index: int
    interval_days: int
    due_date: date
    last_reviewed_at: Optional[datetime]
    last_rating: str
    status: str
    review_count: int
    success_count: int
    notes: str


class RevisionCenterResponse(BaseModel):
    due_today: List[RevisionItemResponse]
    overdue: List[RevisionItemResponse]
    upcoming: List[RevisionItemResponse]
    mastered: List[RevisionItemResponse]
    weak: List[RevisionItemResponse]
    success_rate: float


class RevisionReviewRequest(BaseModel):
    rating: str = Field(pattern="^(Easy|Moderate|Difficult)$")
    notes: Optional[str] = None


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    category: str
    title: str
    message: str
    action_url: str
    is_read: bool
    snoozed_until: Optional[datetime]
    scheduled_for: Optional[datetime]
    delivered_at: Optional[datetime]
    created_at: datetime


class ReminderRuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    category: str
    reminder_time: str
    days_of_week: List[str]
    browser_push_enabled: bool
    in_app_enabled: bool
    is_enabled: bool
    last_triggered_date: Optional[str]


class ReminderRuleCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    category: str = Field(default="daily_plan")
    reminder_time: str = Field(pattern="^([01][0-9]|2[0-3]):[0-5][0-9]$")
    days_of_week: List[str] = Field(
        default=["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    )
    browser_push_enabled: bool = True
    in_app_enabled: bool = True


class ReminderRuleUpdateRequest(BaseModel):
    title: Optional[str] = None
    reminder_time: Optional[str] = Field(
        default=None, pattern="^([01][0-9]|2[0-3]):[0-5][0-9]$"
    )
    days_of_week: Optional[List[str]] = None
    browser_push_enabled: Optional[bool] = None
    in_app_enabled: Optional[bool] = None
    is_enabled: Optional[bool] = None
