"""Pydantic schemas for Roadmaps, Phases, Modules, Topics, Subtopics, and Resources."""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SubtopicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    topic_id: uuid.UUID
    title: str
    is_completed: bool
    order_index: int


class TopicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    phase_id: uuid.UUID
    module_id: uuid.UUID
    title: str
    description: str
    difficulty: str
    estimated_minutes: int
    prerequisites: List[str]
    practice_tasks: List[str]
    project_assignment: str
    status: str
    actual_minutes_spent: int
    personal_notes: str
    revision_status: str
    completed_at: Optional[datetime]
    order_index: int
    subtopics: List[SubtopicResponse] = []


class TopicUpdateRequest(BaseModel):
    status: Optional[str] = Field(
        default=None,
        pattern="^(Not Started|In Progress|Completed|Needs Revision|Blocked)$",
    )
    actual_minutes_spent: Optional[int] = Field(default=None, ge=0)
    add_minutes: Optional[int] = Field(default=None, ge=1, le=600)
    personal_notes: Optional[str] = None
    revision_status: Optional[str] = None


class TopicCreateRequest(BaseModel):
    phase_id: uuid.UUID
    module_id: Optional[uuid.UUID] = None
    title: str = Field(min_length=2, max_length=200)
    description: str = ""
    difficulty: str = Field(default="Medium", pattern="^(Beginner|Intermediate|Advanced|Easy|Medium|Hard)$")
    estimated_minutes: int = Field(default=45, ge=5, le=480)
    practice_task: str = ""


class SubtopicToggleRequest(BaseModel):
    is_completed: bool


class ModuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    phase_id: uuid.UUID
    title: str
    description: str
    order_index: int
    topics: List[TopicResponse] = []


class PhaseSummaryResponse(BaseModel):
    id: uuid.UUID
    phase_number: int
    title: str
    description: str
    project_assignment: str
    total_topics: int
    completed_topics: int
    in_progress_topics: int
    progress_percentage: float
    total_estimated_minutes: int
    actual_minutes_spent: int


class PhaseDetailResponse(PhaseSummaryResponse):
    modules: List[ModuleResponse] = []


class RoadmapResponse(BaseModel):
    id: uuid.UUID
    domain_slug: str
    target_role: str
    title: str
    description: str
    duration_months: int
    total_topics: int
    completed_topics: int
    progress_percentage: float
    phases: List[PhaseDetailResponse] = []


class DomainRoadmapSummary(BaseModel):
    id: uuid.UUID
    domain_slug: str
    target_role: str
    title: str
    description: str
    duration_months: int
    phases_count: int
    total_topics: int
    completed_topics: int
    progress_percentage: float


class ResourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    phase_id: Optional[uuid.UUID]
    topic_id: Optional[uuid.UUID]
    domain_slug: Optional[str] = None
    domain_title: Optional[str] = None
    title: str
    url: str
    platform: str
    resource_type: str
    completion_status: str
    personal_rating: Optional[int]
    is_bookmarked: bool
    url_verified: bool
    verification_note: str
    notes: str
    created_at: datetime


class ResourceCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    url: HttpUrl
    platform: str = Field(min_length=2, max_length=80)
    resource_type: str = Field(min_length=2, max_length=60)
    phase_id: Optional[uuid.UUID] = None
    topic_id: Optional[uuid.UUID] = None
    notes: str = ""


class ResourceUpdateRequest(BaseModel):
    completion_status: Optional[str] = Field(
        default=None,
        pattern="^(Not Started|In Progress|Completed)$",
    )
    personal_rating: Optional[int] = Field(default=None, ge=1, le=5)
    is_bookmarked: Optional[bool] = None
    notes: Optional[str] = None
