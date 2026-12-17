"""Pydantic schemas for Unified Java DSA (Striver A2Z + NeetCode 150) tracker."""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class DSASourceMappingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    source_sheet: str
    sheet_section: str
    sheet_step: str
    sheet_order: int
    is_completed_in_sheet: bool


class DSAAttemptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    problem_id: uuid.UUID
    language: str
    outcome: str
    time_taken_minutes: int
    time_complexity: str
    space_complexity: str
    solution_explanation: str
    code_snippet: str
    confidence_score: int
    created_at: datetime


class DSAProblemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    canonical_slug: str
    title: str
    leetcode_number: Optional[int]
    leetcode_url: str
    needs_url_verification: bool
    difficulty: str
    topic: str
    subtopic: str
    youtube_url: str
    youtube_channel: str
    status: str
    preferred_language: str
    java_solution_notes: str
    time_complexity: str
    space_complexity: str
    attempt_count: int
    confidence_score: int
    personal_notes: str
    github_commit_ref: str
    last_attempted_at: Optional[datetime]
    last_revision_at: Optional[datetime]
    source_mappings: List[DSASourceMappingResponse] = []
    attempts: List[DSAAttemptResponse] = []


class DSASolveRequest(BaseModel):
    language: str = Field(default="Java", min_length=1, max_length=30)
    outcome: str = Field(
        default="Solved",
        pattern="^(Attempted|Solved|Re-solved)$",
    )
    time_taken_minutes: int = Field(default=25, ge=0, le=600)
    time_complexity: str = ""
    space_complexity: str = ""
    solution_explanation: str = ""
    code_snippet: str = ""
    confidence_score: int = Field(default=4, ge=1, le=5)
    github_commit_ref: str = ""


class DSAProblemUpdateRequest(BaseModel):
    status: Optional[str] = Field(
        default=None,
        pattern="^(Not Started|Attempted|Solved|Needs Revision|Re-solved|Mastered)$",
    )
    preferred_language: Optional[str] = None
    java_solution_notes: Optional[str] = None
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None
    confidence_score: Optional[int] = Field(default=None, ge=0, le=5)
    personal_notes: Optional[str] = None
    github_commit_ref: Optional[str] = None
    leetcode_url: Optional[str] = None
    needs_url_verification: Optional[bool] = None


class DSASheetStat(BaseModel):
    sheet: str
    label: str
    total: int
    solved: int
    percentage: float


class DSATopicStat(BaseModel):
    topic: str
    total: int
    solved: int
    percentage: float


class DSADifficultyStat(BaseModel):
    difficulty: str
    total: int
    solved: int
    percentage: float


class DSAStatsResponse(BaseModel):
    total_problems: int
    solved_problems: int
    remaining_problems: int
    completion_percentage: float
    total_attempts: int
    needs_verification_count: int
    sheets: List[DSASheetStat]
    topics: List[DSATopicStat]
    difficulties: List[DSADifficultyStat]


class DSAImportSheetItem(BaseModel):
    sheet: str = Field(pattern="^(striver_a2z|neetcode_150)$")
    section: str = ""
    step: str = ""


class DSAImportProblemItem(BaseModel):
    title: str = Field(min_length=2, max_length=220)
    slug: Optional[str] = None
    lc: Optional[int] = None
    leetcode_url: str = ""
    difficulty: str = Field(default="Medium", pattern="^(Easy|Medium|Hard)$")
    topic: str = Field(min_length=2, max_length=100)
    subtopic: str = ""
    channel: str = "NeetCode"
    needs_verify: bool = False
    sheets: List[DSAImportSheetItem] = []


class DSAImportResponse(BaseModel):
    created_problems: int
    deduplicated_existing: int
    mappings_added: int


class MockInterviewResponse(BaseModel):
    duration_minutes: int
    focus_topics: List[str]
    problems: List[DSAProblemResponse]
