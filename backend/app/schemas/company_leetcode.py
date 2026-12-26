"""Pydantic v2 schemas for company-wise LeetCode questions."""

import uuid
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class CompanySummaryItem(BaseModel):
    slug: str
    name: str
    total_questions: int
    easy_count: int
    medium_count: int
    hard_count: int
    solved_count: int = 0
    count_30d: int = 0
    count_3m: int = 0
    count_6m: int = 0
    count_more_than_6m: int = 0


class CompanyDirectoryResponse(BaseModel):
    total_companies: int
    filtered_companies: int
    total_unique_problems: int
    items: List[CompanySummaryItem]


class CompanyQuestionItem(BaseModel):
    slug: str
    title: str
    leetcode_url: str
    difficulty: str
    frequency: float
    acceptance_rate: float
    topics: List[str]
    timeframes: List[str]
    status: str = "Not Started"
    dsa_problem_id: Optional[uuid.UUID] = None
    preferred_language: str = "Java"
    attempt_count: int = 0
    youtube_url: str = ""


class CompanyQuestionsResponse(BaseModel):
    company: CompanySummaryItem
    total_matching: int
    available_topics: List[str]
    questions: List[CompanyQuestionItem]


class CompanyQuestionSolveRequest(BaseModel):
    outcome: Literal["Attempted", "Solved", "Re-solved"] = "Solved"
    language: str = Field(default="Java", max_length=30)
    time_taken_minutes: int = Field(default=0, ge=0, le=600)
    time_complexity: str = Field(default="", max_length=80)
    space_complexity: str = Field(default="", max_length=80)
    solution_explanation: str = ""
