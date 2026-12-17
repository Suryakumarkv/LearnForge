"""Topics and subtopics endpoints."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.roadmap import SubtopicToggleRequest, TopicResponse, TopicUpdateRequest
from app.services.roadmap_service import RoadmapService

router = APIRouter(prefix="/api/topics", tags=["Topics"])


@router.patch("/{topic_id}", response_model=TopicResponse)
def update_topic(
    topic_id: uuid.UUID,
    payload: TopicUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TopicResponse:
    """Update topic completion status, time spent, personal notes, or revision status."""
    return RoadmapService(db).update_topic(current_user.id, topic_id, payload)


@router.patch("/subtopics/{subtopic_id}", response_model=TopicResponse)
def toggle_subtopic(
    subtopic_id: uuid.UUID,
    payload: SubtopicToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TopicResponse:
    """Toggle completion of a subtopic and return its parent topic."""
    return RoadmapService(db).toggle_subtopic(current_user.id, subtopic_id, payload.is_completed)
