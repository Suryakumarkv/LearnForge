"""Reminder rules and in-app / scheduled notification evaluation service."""

import uuid
from datetime import datetime, timedelta
from typing import List
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.redis_client import cache
from app.models.base import utcnow
from app.models.notification import Notification, ReminderRule
from app.models.revision import RevisionSchedule
from app.models.user import UserPreferences
from app.schemas.planner import (
    NotificationResponse,
    ReminderRuleCreateRequest,
    ReminderRuleResponse,
    ReminderRuleUpdateRequest,
)

DEFAULT_REMINDERS = [
    ("Today's learning plan", "daily_plan", "09:00"),
    ("Start Java DSA practice", "dsa", "09:15"),
    ("AI Engineering learning reminder", "ai", "21:30"),
    ("Update progress and GitHub activity", "github", "22:30"),
]


class NotificationService:
    """Manages configurable user reminders and notification inbox."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def ensure_default_rules(self, user_id: uuid.UUID) -> None:
        existing = self.db.scalar(
            select(ReminderRule.id).where(ReminderRule.user_id == user_id).limit(1)
        )
        if existing is not None:
            return
        for title, cat, r_time in DEFAULT_REMINDERS:
            self.db.add(
                ReminderRule(
                    user_id=user_id,
                    title=title,
                    category=cat,
                    reminder_time=r_time,
                    days_of_week=["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
                    browser_push_enabled=True,
                    in_app_enabled=True,
                    is_enabled=True,
                )
            )
        self.db.commit()

    def list_notifications(self, user_id: uuid.UUID) -> List[NotificationResponse]:
        now = utcnow()
        rows = list(
            self.db.scalars(
                select(Notification)
                .where(
                    Notification.user_id == user_id,
                    (Notification.snoozed_until == None) | (Notification.snoozed_until <= now),  # noqa: E711
                )
                .order_by(Notification.is_read.asc(), Notification.created_at.desc())
                .limit(50)
            )
        )
        return [NotificationResponse.model_validate(n) for n in rows]

    def mark_read(self, user_id: uuid.UUID, notification_id: uuid.UUID) -> NotificationResponse:
        notif = self.db.scalar(
            select(Notification).where(
                Notification.id == notification_id, Notification.user_id == user_id
            )
        )
        if notif is None:
            raise HTTPException(status_code=404, detail="Notification not found.")
        notif.is_read = True
        self.db.commit()
        self.db.refresh(notif)
        return NotificationResponse.model_validate(notif)

    def mark_all_read(self, user_id: uuid.UUID) -> int:
        rows = list(
            self.db.scalars(
                select(Notification).where(
                    Notification.user_id == user_id, Notification.is_read == False  # noqa: E712
                )
            )
        )
        for n in rows:
            n.is_read = True
        self.db.commit()
        return len(rows)

    def clear_all(self, user_id: uuid.UUID) -> int:
        prefs = self.db.scalar(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        tz_name = prefs.timezone if prefs else "Asia/Kolkata"
        try:
            today_str = datetime.now(ZoneInfo(tz_name)).date().isoformat()
        except Exception:
            today_str = datetime.now().date().isoformat()
        cache.set_json(f"rev_notif_dismissed:{user_id}:{today_str}", True, ttl_seconds=86400)
        res = self.db.execute(
            delete(Notification).where(Notification.user_id == user_id)
        )
        self.db.commit()
        return int(res.rowcount or 0)

    def snooze(
        self, user_id: uuid.UUID, notification_id: uuid.UUID, minutes: int = 30
    ) -> NotificationResponse:
        notif = self.db.scalar(
            select(Notification).where(
                Notification.id == notification_id, Notification.user_id == user_id
            )
        )
        if notif is None:
            raise HTTPException(status_code=404, detail="Notification not found.")
        notif.snoozed_until = utcnow() + timedelta(minutes=minutes)
        self.db.commit()
        self.db.refresh(notif)
        return NotificationResponse.model_validate(notif)

    def list_rules(self, user_id: uuid.UUID) -> List[ReminderRuleResponse]:
        self.ensure_default_rules(user_id)
        rows = list(
            self.db.scalars(
                select(ReminderRule)
                .where(ReminderRule.user_id == user_id)
                .order_by(ReminderRule.reminder_time.asc())
            )
        )
        return [ReminderRuleResponse.model_validate(r) for r in rows]

    def create_rule(
        self, user_id: uuid.UUID, payload: ReminderRuleCreateRequest
    ) -> ReminderRuleResponse:
        rule = ReminderRule(
            user_id=user_id,
            title=payload.title.strip(),
            category=payload.category,
            reminder_time=payload.reminder_time,
            days_of_week=payload.days_of_week,
            browser_push_enabled=payload.browser_push_enabled,
            in_app_enabled=payload.in_app_enabled,
            is_enabled=True,
        )
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return ReminderRuleResponse.model_validate(rule)

    def update_rule(
        self,
        user_id: uuid.UUID,
        rule_id: uuid.UUID,
        payload: ReminderRuleUpdateRequest,
    ) -> ReminderRuleResponse:
        rule = self.db.scalar(
            select(ReminderRule).where(
                ReminderRule.id == rule_id, ReminderRule.user_id == user_id
            )
        )
        if rule is None:
            raise HTTPException(status_code=404, detail="Reminder rule not found.")
        for field in (
            "title",
            "reminder_time",
            "days_of_week",
            "browser_push_enabled",
            "in_app_enabled",
            "is_enabled",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(rule, field, val)
        self.db.commit()
        self.db.refresh(rule)
        return ReminderRuleResponse.model_validate(rule)

    def delete_rule(self, user_id: uuid.UUID, rule_id: uuid.UUID) -> None:
        rule = self.db.scalar(
            select(ReminderRule).where(
                ReminderRule.id == rule_id, ReminderRule.user_id == user_id
            )
        )
        if rule is None:
            raise HTTPException(status_code=404, detail="Reminder rule not found.")
        self.db.delete(rule)
        self.db.commit()

    def evaluate_due_reminders(self, user_id: uuid.UUID) -> List[NotificationResponse]:
        """Evaluate active reminder rules & due revisions for the user's current local time."""
        self.ensure_default_rules(user_id)
        prefs = self.db.scalar(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        tz_name = prefs.timezone if prefs else "Asia/Kolkata"
        try:
            local_now = datetime.now(ZoneInfo(tz_name))
        except Exception:
            local_now = datetime.now()

        today_str = local_now.date().isoformat()
        weekday = local_now.strftime("%a").lower()[:3]
        hhmm = local_now.strftime("%H:%M")

        created: List[Notification] = []
        rules = list(
            self.db.scalars(
                select(ReminderRule).where(
                    ReminderRule.user_id == user_id, ReminderRule.is_enabled == True  # noqa: E712
                )
            )
        )
        for rule in rules:
            if weekday not in [d.lower()[:3] for d in rule.days_of_week]:
                continue
            if rule.last_triggered_date == today_str:
                continue
            if hhmm >= rule.reminder_time:
                action = (
                    "/dsa"
                    if rule.category == "dsa"
                    else "/github"
                    if rule.category == "github"
                    else "/today"
                )
                notif = Notification(
                    user_id=user_id,
                    category=rule.category,
                    title=rule.title,
                    message=f"Scheduled {rule.reminder_time} ({tz_name}) study reminder.",
                    action_url=action,
                    delivered_at=utcnow(),
                )
                self.db.add(notif)
                rule.last_triggered_date = today_str
                created.append(notif)

        # Also check due revisions today if not already notified today
        due_revs = list(
            self.db.scalars(
                select(RevisionSchedule).where(
                    RevisionSchedule.user_id == user_id,
                    RevisionSchedule.status != "Mastered",
                    RevisionSchedule.due_date <= local_now.date(),
                )
            )
        )
        if due_revs and not cache.get_json(f"rev_notif_dismissed:{user_id}:{today_str}"):
            existing_rev_notif = self.db.scalar(
                select(Notification).where(
                    Notification.user_id == user_id,
                    Notification.category == "revision",
                    Notification.title.ilike(f"%{today_str}%"),
                )
            )
            if existing_rev_notif is None:
                notif = Notification(
                    user_id=user_id,
                    category="revision",
                    title=f"{len(due_revs)} Revision(s) Due ({today_str})",
                    message=f"Topics/DSA due for spaced repetition: {', '.join(r.title for r in due_revs[:3])}.",
                    action_url="/revision",
                    delivered_at=utcnow(),
                )
                self.db.add(notif)
                created.append(notif)

        if created:
            self.db.commit()
            for n in created:
                self.db.refresh(n)

        return [NotificationResponse.model_validate(n) for n in created]
