"""API router for the 6-Month Backend Engineering Roadmap & Daily Deliverables."""

import uuid
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.backend_roadmap import (
    Backend6MRoadmapResponse,
    BackendMilestoneResponse,
    BackendMilestoneUpdateRequest,
    BackendPlanConfigResponse,
    BackendPlanConfigUpdateRequest,
    BackendSkillItemResponse,
    BackendSkillUpdateRequest,
    DailyDeliverableCreateRequest,
    DailyDeliverableResponse,
    DailyDeliverableUpdateRequest,
    DailyDeliverablesDayResponse,
)
from app.services.backend_roadmap_service import BackendRoadmapService

router = APIRouter(prefix="/api/backend-roadmap", tags=["6-Month Backend Roadmap"])


@router.get("", response_model=Backend6MRoadmapResponse)
def get_backend_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Backend6MRoadmapResponse:
    """Return the complete 6-Month Backend Engineering Roadmap, 30-milestone tracker, and today's deliverables."""
    return BackendRoadmapService(db).get_full_roadmap(current_user.id)


@router.patch("/config", response_model=BackendPlanConfigResponse)
def update_backend_plan_config(
    payload: BackendPlanConfigUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BackendPlanConfigResponse:
    """Update active curriculum week (1..24) or daily 3-hour study block allocation."""
    return BackendRoadmapService(db).update_config(current_user.id, payload)


@router.patch("/milestones/{milestone_id}", response_model=BackendMilestoneResponse)
def toggle_backend_milestone(
    milestone_id: uuid.UUID,
    payload: BackendMilestoneUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BackendMilestoneResponse:
    """Toggle completion of one of the 30 monthly milestones."""
    return BackendRoadmapService(db).toggle_milestone(
        current_user.id, milestone_id, payload.is_completed
    )


@router.post("/milestones/reset", response_model=Backend6MRoadmapResponse)
def reset_backend_milestones(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Backend6MRoadmapResponse:
    """Reset the 30-milestone tracker back to 0 of 30 completed."""
    return BackendRoadmapService(db).reset_milestones(current_user.id)


@router.patch("/skills/{skill_id}", response_model=BackendSkillItemResponse)
def update_backend_skill_item(
    skill_id: uuid.UUID,
    payload: BackendSkillUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BackendSkillItemResponse:
    """Toggle completion or save notes for a Skill Map, Week curriculum, or Standard item."""
    return BackendRoadmapService(db).update_skill_item(current_user.id, skill_id, payload)


@router.get("/deliverables", response_model=DailyDeliverablesDayResponse)
def get_daily_deliverables(
    target_date: Optional[date] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyDeliverablesDayResponse:
    """Get or auto-generate the 4 daily backend engineering deliverables for today (or a date)."""
    return BackendRoadmapService(db).get_or_create_daily_deliverables(
        current_user.id, target_date=target_date
    )


@router.post("/deliverables", response_model=DailyDeliverablesDayResponse, status_code=status.HTTP_201_CREATED)
def create_daily_deliverable(
    payload: DailyDeliverableCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyDeliverablesDayResponse:
    """Add a custom daily deliverable."""
    return BackendRoadmapService(db).create_deliverable(current_user.id, payload)


@router.post("/deliverables/regenerate", response_model=DailyDeliverablesDayResponse)
def regenerate_daily_deliverables(
    target_date: Optional[date] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyDeliverablesDayResponse:
    """Refresh uncompleted auto-generated deliverables to match the currently selected curriculum week."""
    return BackendRoadmapService(db).regenerate_daily_deliverables(
        current_user.id, target_date=target_date
    )


@router.patch("/deliverables/{deliverable_id}", response_model=DailyDeliverableResponse)
def update_daily_deliverable(
    deliverable_id: uuid.UUID,
    payload: DailyDeliverableUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyDeliverableResponse:
    """Mark a daily deliverable complete, log proof/GitHub link, or update actual minutes."""
    return BackendRoadmapService(db).update_deliverable(
        current_user.id, deliverable_id, payload
    )


@router.delete("/deliverables/{deliverable_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_daily_deliverable(
    deliverable_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a daily deliverable."""
    BackendRoadmapService(db).delete_deliverable(current_user.id, deliverable_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
