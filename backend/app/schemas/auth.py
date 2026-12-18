"""Authentication and user profile schemas."""

import uuid
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=10)


class UserPreferencesResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    primary_career_goal: str
    secondary_career_goal: str
    active_domain_slug: str = "ai-engineering"
    dsa_language: str
    ai_language: str
    backend_framework: str
    skill_levels: Dict[str, Any]
    daily_study_minutes: int
    ai_allocation_minutes: int
    dsa_allocation_minutes: int
    project_revision_minutes: int
    work_schedule_start: str
    work_schedule_end: str
    preferred_study_slots: List[Dict[str, Any]]
    timezone: str
    roadmap_duration_months: int
    target_completion_date: Optional[date]
    weekly_study_goal_hours: int
    daily_dsa_problem_target: int
    dsa_difficulty_preference: str
    reminder_frequency: str
    theme_mode: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str
    is_active: bool
    onboarding_completed: bool
    demo_mode: bool
    created_at: datetime
    preferences: Optional[UserPreferencesResponse] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserResponse
