"""User profile and study preferences settings endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import UserResponse
from app.schemas.projects_analytics import SettingsUpdateRequest
from app.services.settings_service import SettingsService

router = APIRouter(prefix="/api/settings", tags=["Settings"])


@router.get("", response_model=UserResponse)
def get_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """Retrieve current user profile and study preferences."""
    return SettingsService(db).get_settings(current_user.id)


@router.patch("", response_model=UserResponse)
def update_settings(
    payload: SettingsUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """Update daily study hours, allocation, timezone, goals, theme, and onboarding."""
    return SettingsService(db).update_settings(current_user.id, payload)
