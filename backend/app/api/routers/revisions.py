"""Spaced repetition revision endpoints (Day 1, 3, 7, 14, 30)."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.planner import (
    RevisionCenterResponse,
    RevisionItemResponse,
    RevisionReviewRequest,
)
from app.services.revision_service import RevisionService

router = APIRouter(tags=["Revision Center"])


@router.get("/api/revisions", response_model=RevisionCenterResponse)
@router.get("/api/dsa/revisions", response_model=RevisionCenterResponse)
def get_revision_center(
    item_type: Optional[str] = Query(default=None, pattern="^(topic|dsa)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RevisionCenterResponse:
    """Return due today, overdue, upcoming, mastered, and weak revision queues."""
    return RevisionService(db).get_revision_center(current_user.id, item_type=item_type)


@router.post("/api/revisions/{revision_id}/review", response_model=RevisionItemResponse)
@router.post("/api/dsa/revisions/{revision_id}/review", response_model=RevisionItemResponse)
def review_revision_item(
    revision_id: uuid.UUID,
    payload: RevisionReviewRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RevisionItemResponse:
    """Mark a revision item as Easy, Moderate, or Difficult and reschedule next review date."""
    return RevisionService(db).review_item(current_user.id, revision_id, payload)
