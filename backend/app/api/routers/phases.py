"""Roadmap phases endpoints."""

import uuid
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.roadmap import PhaseDetailResponse, PhaseSummaryResponse
from app.services.roadmap_service import RoadmapService

router = APIRouter(prefix="/api/phases", tags=["Phases"])


@router.get("", response_model=List[PhaseSummaryResponse])
def list_phases(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[PhaseSummaryResponse]:
    """List summary metrics for all 7 roadmap phases."""
    return RoadmapService(db).list_phases(current_user.id)


@router.get("/{phase_id}", response_model=PhaseDetailResponse)
def get_phase(
    phase_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PhaseDetailResponse:
    """Return full module and topic breakdown for a single phase."""
    return RoadmapService(db).get_phase(current_user.id, phase_id)
