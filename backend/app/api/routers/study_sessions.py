"""Study timer and session logging endpoints."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.planner import (
    StudySessionResponse,
    StudySessionStartRequest,
    StudySessionStopRequest,
)
from app.services.planner_service import PlannerService

router = APIRouter(prefix="/api/study-sessions", tags=["Study Sessions"])


@router.get("", response_model=List[StudySessionResponse])
def list_study_sessions(
    limit: int = Query(default=30, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[StudySessionResponse]:
    """List recent study timer sessions."""
    return PlannerService(db).list_sessions(current_user.id, limit=limit)


@router.get("/active", response_model=Optional[StudySessionResponse])
def get_active_study_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Optional[StudySessionResponse]:
    """Return the currently running study timer session, if any."""
    return PlannerService(db).get_active_session(current_user.id)


@router.post("/start", response_model=StudySessionResponse)
def start_study_session(
    payload: StudySessionStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudySessionResponse:
    """Start a new timed study session."""
    return PlannerService(db).start_session(current_user.id, payload)


@router.post("/{session_id}/stop", response_model=StudySessionResponse)
def stop_study_session(
    session_id: uuid.UUID,
    payload: StudySessionStopRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudySessionResponse:
    """Stop an active study session and record duration."""
    return PlannerService(db).stop_session(current_user.id, session_id, payload)
