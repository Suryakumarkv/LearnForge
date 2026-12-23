"""Pydantic schemas for the AI Learning Service & external AI provider integration."""

import uuid
from typing import List, Optional

from pydantic import BaseModel, Field


class AIProviderStatusResponse(BaseModel):
    provider_configured: bool
    provider_mode: str
    model: str
    notice: str


class AIStudyGuideRequest(BaseModel):
    domain_slug: str = "ai-engineering"
    topic_id: Optional[uuid.UUID] = None
    focus_question: str = Field(default="", max_length=600)


class AIStudyGuideResponse(BaseModel):
    provider_mode: str
    topic_title: str
    difficulty: str
    summary: str
    key_concepts: List[str]
    hands_on_plan: List[str]
    interview_questions: List[str]
    recommended_resources: List[str]
