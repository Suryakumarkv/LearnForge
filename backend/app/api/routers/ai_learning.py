"""API Router: AI Learning endpoints delegating strictly to AILearningService."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.ai_learning import (
    AIProviderStatusResponse,
    AIStudyGuideRequest,
    AIStudyGuideResponse,
)
from app.services.ai_learning_service import AILearningService

router = APIRouter(prefix="/api/ai-learning", tags=["AI Learning"])


@router.get("/status", response_model=AIProviderStatusResponse)
def get_ai_provider_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AIProviderStatusResponse:
    """Return whether external AI Provider credentials are configured."""
    _ = current_user
    return AILearningService(db).get_provider_status()


@router.post("/study-guide", response_model=AIStudyGuideResponse)
def generate_ai_study_guide(
    payload: AIStudyGuideRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AIStudyGuideResponse:
    """Generate a topic study guide via AI Learning Service + optional External AI Provider."""
    return AILearningService(db).generate_study_guide(current_user.id, payload)
