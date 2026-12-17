"""Roadmap endpoints supporting all engineering domains."""

from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.roadmap import DomainRoadmapSummary, RoadmapResponse
from app.services.roadmap_service import RoadmapService

router = APIRouter(prefix="/api/roadmaps", tags=["Roadmaps"])


@router.get("/domains", response_model=List[DomainRoadmapSummary])
def list_domain_roadmaps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[DomainRoadmapSummary]:
    """List all engineering domain roadmaps with live completion statistics."""
    return RoadmapService(db).list_domain_roadmaps(current_user.id)


@router.get("", response_model=RoadmapResponse)
def get_my_roadmap(
    domain: str = Query(default="ai-engineering"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RoadmapResponse:
    """Return the selected domain roadmap with phases, modules, topics, and computed progress."""
    return RoadmapService(db).get_active_roadmap(current_user.id, domain_slug=domain)
