"""Pydantic v2 request and response schemas for the separate Job Tracker application."""

import uuid
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

APPLICATION_STATUS_PATTERN = (
    "^(Interested|Applied|Online Assessment|Technical Interview|"
    "Managerial Interview|HR Interview|Offer Received|Rejected|Withdrawn)$"
)
WORK_MODE_PATTERN = "^(Remote|Hybrid|Onsite)$"
INTERVIEW_OUTCOME_PATTERN = "^(Scheduled|Passed|Pending|Failed|Cancelled|Rescheduled)$"
PREP_CATEGORY_PATTERN = (
    "^(DSA Question|LeetCode Problem|System Design|LLD|"
    "Backend Interview|Interview Experience|Technical Documentation|YouTube Tutorial|Personal Note)$"
)


class CompanyCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    careers_url: str = Field(default="", max_length=500)
    website_url: str = Field(default="", max_length=500)
    industry: str = Field(default="", max_length=120)
    location: str = Field(default="", max_length=160)
    notes: str = ""


class CompanyUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    careers_url: Optional[str] = Field(default=None, max_length=500)
    website_url: Optional[str] = Field(default=None, max_length=500)
    industry: Optional[str] = Field(default=None, max_length=120)
    location: Optional[str] = Field(default=None, max_length=160)
    notes: Optional[str] = None


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    careers_url: str
    website_url: str
    industry: str
    location: str
    notes: str
    applications_count: int = 0
    resources_count: int = 0
    created_at: datetime


class StatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    from_status: Optional[str]
    to_status: str
    note: str
    changed_at: datetime


class InterviewCreateRequest(BaseModel):
    application_id: uuid.UUID
    interview_round: str = Field(min_length=2, max_length=120)
    scheduled_at: datetime
    duration_minutes: int = Field(default=60, ge=15, le=480)
    meeting_link: str = Field(default="", max_length=500)
    preparation_notes: str = ""
    reminder_enabled: bool = True
    reminder_minutes_before: int = Field(default=60, ge=5, le=10080)
    feedback: str = ""
    outcome: str = Field(default="Scheduled", pattern=INTERVIEW_OUTCOME_PATTERN)


class InterviewUpdateRequest(BaseModel):
    interview_round: Optional[str] = Field(default=None, min_length=2, max_length=120)
    scheduled_at: Optional[datetime] = None
    duration_minutes: Optional[int] = Field(default=None, ge=15, le=480)
    meeting_link: Optional[str] = Field(default=None, max_length=500)
    preparation_notes: Optional[str] = None
    reminder_enabled: Optional[bool] = None
    reminder_minutes_before: Optional[int] = Field(default=None, ge=5, le=10080)
    feedback: Optional[str] = None
    outcome: Optional[str] = Field(default=None, pattern=INTERVIEW_OUTCOME_PATTERN)


class InterviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    company_id: uuid.UUID
    company_name: str = ""
    job_title: str = ""
    interview_round: str
    scheduled_at: datetime
    duration_minutes: int
    meeting_link: str
    preparation_notes: str
    reminder_enabled: bool
    reminder_minutes_before: int
    feedback: str
    outcome: str
    created_at: datetime


class PrepResourceCreateRequest(BaseModel):
    company_id: uuid.UUID
    application_id: Optional[uuid.UUID] = None
    category: str = Field(pattern=PREP_CATEGORY_PATTERN)
    title: str = Field(min_length=2, max_length=240)
    url: str = Field(default="", max_length=500)
    notes: str = ""


class PrepResourceUpdateRequest(BaseModel):
    category: Optional[str] = Field(default=None, pattern=PREP_CATEGORY_PATTERN)
    title: Optional[str] = Field(default=None, min_length=2, max_length=240)
    url: Optional[str] = Field(default=None, max_length=500)
    notes: Optional[str] = None
    is_completed: Optional[bool] = None


class PrepResourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    application_id: Optional[uuid.UUID]
    company_name: str = ""
    job_title: str = ""
    category: str
    title: str
    url: str
    notes: str
    is_completed: bool
    created_at: datetime


class JobApplicationCreateRequest(BaseModel):
    company_name: str = Field(min_length=1, max_length=160)
    job_title: str = Field(min_length=2, max_length=200)
    job_description: str = ""
    job_posting_url: str = Field(default="", max_length=500)
    company_careers_url: str = Field(default="", max_length=500)
    location: str = Field(default="", max_length=160)
    work_mode: str = Field(default="Hybrid", pattern=WORK_MODE_PATTERN)
    salary_package: str = Field(default="", max_length=120)
    date_applied: Optional[date] = None
    status: str = Field(default="Applied", pattern=APPLICATION_STATUS_PATTERN)
    personal_notes: str = ""


class JobApplicationUpdateRequest(BaseModel):
    company_name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    job_title: Optional[str] = Field(default=None, min_length=2, max_length=200)
    job_description: Optional[str] = None
    job_posting_url: Optional[str] = Field(default=None, max_length=500)
    company_careers_url: Optional[str] = Field(default=None, max_length=500)
    location: Optional[str] = Field(default=None, max_length=160)
    work_mode: Optional[str] = Field(default=None, pattern=WORK_MODE_PATTERN)
    salary_package: Optional[str] = Field(default=None, max_length=120)
    date_applied: Optional[date] = None
    status: Optional[str] = Field(default=None, pattern=APPLICATION_STATUS_PATTERN)
    personal_notes: Optional[str] = None


class JobApplicationStatusUpdateRequest(BaseModel):
    status: str = Field(pattern=APPLICATION_STATUS_PATTERN)
    note: str = ""


class JobApplicationSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    company_name: str
    job_title: str
    job_description: str
    job_posting_url: str
    company_careers_url: str
    location: str
    work_mode: str
    salary_package: str
    date_applied: date
    status: str
    personal_notes: str
    interviews_count: int = 0
    resources_count: int = 0
    created_at: datetime
    updated_at: datetime


class JobApplicationDetailResponse(JobApplicationSummaryResponse):
    status_history: List[StatusHistoryResponse] = []
    interviews: List[InterviewResponse] = []
    prep_resources: List[PrepResourceResponse] = []


class JobDashboardResponse(BaseModel):
    total_applications: int
    applications_in_progress: int
    interviews_scheduled: int
    offers_received: int
    rejected_applications: int
    upcoming_interviews: List[InterviewResponse]
    recent_applications: List[JobApplicationSummaryResponse]


class TimelinePoint(BaseModel):
    period: str
    count: int


class StatusCountItem(BaseModel):
    status: str
    count: int


class CompanyCountItem(BaseModel):
    company_name: str
    count: int


class JobAnalyticsResponse(BaseModel):
    total_applications: int
    applications_in_progress: int
    interviews_scheduled: int
    interview_conversion_rate: float
    offers_received: int
    rejected_applications: int
    withdrawn_applications: int
    applications_over_time: List[TimelinePoint]
    applications_by_status: List[StatusCountItem]
    company_distribution: List[CompanyCountItem]
    upcoming_interviews: List[InterviewResponse]
