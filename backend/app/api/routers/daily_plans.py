"""Daily learning planner endpoints."""

import uuid
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.planner import (
    DailyPlanResponse,
    DailyTaskCreateRequest,
    DailyTaskResponse,
    DailyTaskUpdateRequest,
)
from app.services.planner_service import PlannerService

router = APIRouter(prefix="/api/daily-plans", tags=["Daily Planner"])


@router.get("/today", response_model=DailyPlanResponse)
def get_today_plan(
    target_date: Optional[date] = Query(default=None),
    domain: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyPlanResponse:
    """Return or auto-generate the daily study plan for today (or a specific date/domain)."""
    return PlannerService(db).get_or_create_plan(
        current_user.id, target_date=target_date, domain_slug=domain
    )


@router.post("/rollover", response_model=DailyPlanResponse)
def rollover_incomplete(
    from_date: Optional[date] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyPlanResponse:
    """Carry over incomplete non-checklist tasks from yesterday into today's plan."""
    return PlannerService(db).rollover_incomplete_tasks(current_user.id, from_date=from_date)


@router.post("/tasks", response_model=DailyPlanResponse)
def add_daily_task(
    payload: DailyTaskCreateRequest,
    plan_date: Optional[date] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyPlanResponse:
    """Add a custom task to today's or a selected date's plan."""
    svc = PlannerService(db)
    target = plan_date or svc._user_today(current_user.id)
    return svc.add_task(current_user.id, target, payload)


@router.patch("/tasks/{task_id}", response_model=DailyTaskResponse)
def update_daily_task(
    task_id: uuid.UUID,
    payload: DailyTaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyTaskResponse:
    """Toggle task completion, log actual minutes, or adjust schedule."""
    return PlannerService(db).update_task(current_user.id, task_id, payload)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_daily_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a daily study task."""
    PlannerService(db).delete_task(current_user.id, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/switch-domain", response_model=DailyPlanResponse)
def switch_active_roadmap_domain(
    domain: str = Query(..., min_length=2, max_length=100),
    dsa_language: Optional[str] = Query(default=None, max_length=40),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DailyPlanResponse:
    """Set the active study roadmap track & coding language, refreshing uncompleted today tasks dynamically."""
    return PlannerService(db).switch_active_domain_and_refresh_plan(
        current_user.id, domain, dsa_language=dsa_language
    )
