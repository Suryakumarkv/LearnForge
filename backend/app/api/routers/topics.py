"""Topics and subtopics endpoints."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.roadmap import (
    SubtopicToggleRequest,
    TopicCreateRequest,
    TopicResponse,
    TopicUpdateRequest,
)
from app.services.roadmap_service import RoadmapService

router = APIRouter(prefix="/api/topics", tags=["Topics"])


@router.post("", response_model=TopicResponse, status_code=status.HTTP_201_CREATED)
def create_custom_topic(
    payload: TopicCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TopicResponse:
    """Add a user-defined custom topic to any roadmap phase."""
    return RoadmapService(db).create_topic(current_user.id, payload)


@router.patch("/{topic_id}", response_model=TopicResponse)
def update_topic(
    topic_id: uuid.UUID,
    payload: TopicUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TopicResponse:
    """Update topic completion status, time spent, personal notes, or revision status."""
    return RoadmapService(db).update_topic(current_user.id, topic_id, payload)


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_custom_topic(
    topic_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Remove a topic from the user's roadmap."""
    RoadmapService(db).delete_topic(current_user.id, topic_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/subtopics/{subtopic_id}", response_model=TopicResponse)
def toggle_subtopic(
    subtopic_id: uuid.UUID,
    payload: SubtopicToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TopicResponse:
    """Toggle completion of a subtopic and return its parent topic."""
    return RoadmapService(db).toggle_subtopic(current_user.id, subtopic_id, payload.is_completed)
