"""Projects Kanban, milestones, and tasks endpoints."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.projects_analytics import (
    ProjectCreateRequest,
    ProjectMilestoneCreateRequest,
    ProjectMilestoneUpdateRequest,
    ProjectResponse,
    ProjectTaskCreateRequest,
    ProjectTaskUpdateRequest,
    ProjectUpdateRequest,
)
from app.services.project_service import ProjectService

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.get("", response_model=List[ProjectResponse])
def list_projects(
    domain: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[ProjectResponse]:
    """List all seeded and custom portfolio projects with milestones and Kanban tasks."""
    return ProjectService(db).list_projects(current_user.id, domain_slug=domain)


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Create a new tracked project."""
    return ProjectService(db).create_project(current_user.id, payload)


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Update project Kanban column, GitHub repo URL, demo URL, or documentation."""
    return ProjectService(db).update_project(current_user.id, project_id, payload)


@router.post("/{project_id}/tasks", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def add_project_task(
    project_id: uuid.UUID,
    payload: ProjectTaskCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Add a task to a project."""
    return ProjectService(db).add_task(current_user.id, project_id, payload)


@router.patch("/tasks/{task_id}", response_model=ProjectResponse)
def update_project_task(
    task_id: uuid.UUID,
    payload: ProjectTaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Update a project task's Kanban status or title."""
    return ProjectService(db).update_task(current_user.id, task_id, payload)


@router.post("/{project_id}/milestones", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def add_project_milestone(
    project_id: uuid.UUID,
    payload: ProjectMilestoneCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Add a milestone to a project."""
    return ProjectService(db).add_milestone(current_user.id, project_id, payload)


@router.patch("/milestones/{milestone_id}", response_model=ProjectResponse)
def update_project_milestone(
    milestone_id: uuid.UUID,
    payload: ProjectMilestoneUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Toggle or rename a project milestone."""
    return ProjectService(db).update_milestone(current_user.id, milestone_id, payload)
