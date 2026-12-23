"""Pydantic v2 schemas for the 6-Month Backend Engineering Roadmap and Daily Deliverables."""

import uuid
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class BackendMilestoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    month_number: int
    month_title: str
    title: str
    order_index: int
    is_completed: bool
    completed_at: Optional[datetime]


class BackendMilestoneUpdateRequest(BaseModel):
    is_completed: bool


class BackendSkillItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    section_type: str
    section_key: str
    item_key: str
    title: str
    is_completed: bool
    notes: str
    completed_at: Optional[datetime]


class BackendSkillUpdateRequest(BaseModel):
    is_completed: Optional[bool] = None
    notes: Optional[str] = None


class BackendPlanConfigResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    start_date: date
    current_week: int
    daily_backend_minutes: int
    daily_dsa_minutes: int
    daily_project_minutes: int
    daily_revision_minutes: int


class BackendPlanConfigUpdateRequest(BaseModel):
    current_week: Optional[int] = Field(default=None, ge=1, le=24)
    daily_backend_minutes: Optional[int] = Field(default=None, ge=15, le=360)
    daily_dsa_minutes: Optional[int] = Field(default=None, ge=15, le=240)
    daily_project_minutes: Optional[int] = Field(default=None, ge=10, le=240)
    daily_revision_minutes: Optional[int] = Field(default=None, ge=5, le=120)


class DailyDeliverableResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    deliverable_date: date
    week_number: int
    month_number: int
    track: str
    title: str
    description: str
    acceptance_criteria: str
    estimated_minutes: int
    actual_minutes: int
    is_completed: bool
    proof_note: str
    github_url: str
    completed_at: Optional[datetime]
    is_custom: bool
    order_index: int


class DailyDeliverableCreateRequest(BaseModel):
    track: str = Field(default="backend", pattern="^(backend|dsa|project|revision)$")
    title: str = Field(min_length=2, max_length=240)
    description: str = ""
    acceptance_criteria: str = ""
    estimated_minutes: int = Field(default=30, ge=5, le=480)
    deliverable_date: Optional[date] = None


class DailyDeliverableUpdateRequest(BaseModel):
    is_completed: Optional[bool] = None
    actual_minutes: Optional[int] = Field(default=None, ge=0, le=600)
    proof_note: Optional[str] = None
    github_url: Optional[str] = Field(default=None, max_length=500)
    title: Optional[str] = Field(default=None, min_length=2, max_length=240)


class DailyDeliverablesDayResponse(BaseModel):
    deliverable_date: date
    current_week: int
    current_month: int
    week_title: str
    month_deliverable_title: str
    completed_count: int
    total_count: int
    completion_percentage: float
    total_estimated_minutes: int
    total_actual_minutes: int
    items: List[DailyDeliverableResponse]


class SkillPillarView(BaseModel):
    number: str
    key: str
    title: str
    summary: str
    completed_count: int
    total_count: int
    progress_percentage: float
    items: List[BackendSkillItemResponse]


class WeekSequenceView(BaseModel):
    week_number: int
    label: str
    range: str
    title: str
    daily_backend_deliverable: dict
    items: List[BackendSkillItemResponse]


class MonthSequenceView(BaseModel):
    month: int
    badge: str
    title: str
    milestone: str
    deliverable_title: str
    deliverable_items: List[str]
    completed_topics: int
    total_topics: int
    progress_percentage: float
    weeks: List[WeekSequenceView]


class MilestoneMonthGroup(BaseModel):
    month_number: int
    month_title: str
    completed_count: int
    total_count: int
    milestones: List[BackendMilestoneResponse]


class FlagshipProjectView(BaseModel):
    id: Optional[uuid.UUID] = None
    level: str
    title: str
    demonstrates: str
    description: str
    tech_stack: List[str]
    highlights: List[str]
    status: str = "Backlog"
    progress_percentage: float = 0.0


class CuratedResourceView(BaseModel):
    subject: str
    title: str
    url: str
    platform: str
    resource_type: str
    completion_status: str = "Not Started"
    is_bookmarked: bool = False


class TargetStandardView(BaseModel):
    id: uuid.UUID
    skill: str
    target: str
    is_completed: bool


class Backend6MRoadmapResponse(BaseModel):
    overview: dict
    config: BackendPlanConfigResponse
    overall_milestone_progress: float
    milestones_completed: int
    milestones_total: int
    overall_skill_progress: float
    skills_completed: int
    skills_total: int
    milestone_months: List[MilestoneMonthGroup]
    skill_pillars: List[SkillPillarView]
    months_sequence: List[MonthSequenceView]
    flagship_projects: List[FlagshipProjectView]
    java_track: dict
    curated_resources: List[CuratedResourceView]
    target_standards: List[TargetStandardView]
    today_deliverables: DailyDeliverablesDayResponse
