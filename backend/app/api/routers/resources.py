"""Learning resources library endpoints."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.roadmap import (
    ResourceCreateRequest,
    ResourceResponse,
    ResourceUpdateRequest,
)
from app.services.roadmap_service import RoadmapService

router = APIRouter(prefix="/api/resources", tags=["Resources"])


@router.get("", response_model=List[ResourceResponse])
def list_resources(
    phase_id: Optional[uuid.UUID] = Query(default=None),
    domain: Optional[str] = Query(default=None),
    resource_type: Optional[str] = Query(default=None),
    platform: Optional[str] = Query(default=None),
    bookmarked: Optional[bool] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[ResourceResponse]:
    """List and filter learning resources across any engineering domain."""
    return RoadmapService(db).list_resources(
        current_user.id,
        phase_id=phase_id,
        domain=domain,
        resource_type=resource_type,
        platform=platform,
        bookmarked=bookmarked,
        search=search,
    )


@router.post("", response_model=ResourceResponse, status_code=status.HTTP_201_CREATED)
def create_resource(
    payload: ResourceCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResourceResponse:
    """Add a new learning resource with URL validation."""
    return RoadmapService(db).create_resource(current_user.id, payload)


@router.patch("/{resource_id}", response_model=ResourceResponse)
def update_resource(
    resource_id: uuid.UUID,
    payload: ResourceUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResourceResponse:
    """Update resource status, rating, bookmark, or notes."""
    return RoadmapService(db).update_resource(current_user.id, resource_id, payload)


@router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resource(
    resource_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete a learning resource."""
    RoadmapService(db).delete_resource(current_user.id, resource_id)
