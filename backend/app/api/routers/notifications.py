"""In-app notifications and configurable study reminder endpoints."""

import uuid
from typing import List

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.planner import (
    NotificationResponse,
    ReminderRuleCreateRequest,
    ReminderRuleResponse,
    ReminderRuleUpdateRequest,
)
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/api/notifications", tags=["Notifications & Reminders"])


@router.get("", response_model=List[NotificationResponse])
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[NotificationResponse]:
    """List active in-app notifications."""
    return NotificationService(db).list_notifications(current_user.id)


@router.post("/evaluate-reminders", response_model=List[NotificationResponse])
def evaluate_reminders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[NotificationResponse]:
    """Evaluate due study reminders and revision alerts for current user local time."""
    return NotificationService(db).evaluate_due_reminders(current_user.id)


@router.post("/read-all")
def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark all notifications read."""
    count = NotificationService(db).mark_all_read(current_user.id)
    return {"marked_read": count}


@router.delete("")
def clear_all_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Clear all notifications for the current user."""
    count = NotificationService(db).clear_all(current_user.id)
    return {"cleared": count}


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NotificationResponse:
    """Mark a single notification as read."""
    return NotificationService(db).mark_read(current_user.id, notification_id)


@router.patch("/{notification_id}/snooze", response_model=NotificationResponse)
def snooze_notification(
    notification_id: uuid.UUID,
    minutes: int = Query(default=30, ge=5, le=1440),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NotificationResponse:
    """Snooze a notification for the specified minutes."""
    return NotificationService(db).snooze(current_user.id, notification_id, minutes=minutes)


@router.get("/rules", response_model=List[ReminderRuleResponse])
def list_reminder_rules(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[ReminderRuleResponse]:
    """List configurable daily reminder rules."""
    return NotificationService(db).list_rules(current_user.id)


@router.post("/rules", response_model=ReminderRuleResponse, status_code=status.HTTP_201_CREATED)
def create_reminder_rule(
    payload: ReminderRuleCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReminderRuleResponse:
    """Create a custom reminder schedule."""
    return NotificationService(db).create_rule(current_user.id, payload)


@router.patch("/rules/{rule_id}", response_model=ReminderRuleResponse)
def update_reminder_rule(
    rule_id: uuid.UUID,
    payload: ReminderRuleUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReminderRuleResponse:
    """Update reminder time, enabled status, or days of week."""
    return NotificationService(db).update_rule(current_user.id, rule_id, payload)


@router.delete("/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder_rule(
    rule_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete a reminder rule."""
    NotificationService(db).delete_rule(current_user.id, rule_id)
