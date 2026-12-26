"""Data access repository for Daily Plans, Daily Tasks, Study Sessions, Deliverables, Notifications, and Reminders."""

import uuid
from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, selectinload

from app.models.backend_roadmap import DailyDeliverable
from app.models.notification import Notification, ReminderRule
from app.models.planner import DailyPlan, DailyTask, StudySession


class TaskRepository:
    """Encapsulates persistence for daily tasks, study sessions, deliverables, notifications & reminders."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # ---- Daily Plans & Tasks ----

    def get_daily_plan(self, user_id: uuid.UUID, plan_date: date) -> Optional[DailyPlan]:
        return self.db.scalar(
            select(DailyPlan)
            .where(DailyPlan.user_id == user_id, DailyPlan.plan_date == plan_date)
            .options(selectinload(DailyPlan.tasks))
            .execution_options(populate_existing=True)
        )

    def add_daily_plan(self, plan: DailyPlan) -> DailyPlan:
        self.db.add(plan)
        self.db.flush()
        return plan

    def add_daily_task(self, task: DailyTask) -> DailyTask:
        self.db.add(task)
        return task

    def get_daily_task(self, user_id: uuid.UUID, task_id: uuid.UUID) -> Optional[DailyTask]:
        return self.db.scalar(
            select(DailyTask).where(DailyTask.id == task_id, DailyTask.user_id == user_id)
        )

    def delete_daily_task(self, task: DailyTask) -> None:
        self.db.delete(task)

    # ---- Study Sessions ----

    def list_active_sessions(self, user_id: uuid.UUID) -> List[StudySession]:
        return list(
            self.db.scalars(
                select(StudySession).where(
                    StudySession.user_id == user_id,
                    StudySession.is_active == True,  # noqa: E712
                )
            )
        )

    def get_latest_active_session(self, user_id: uuid.UUID) -> Optional[StudySession]:
        return self.db.scalar(
            select(StudySession)
            .where(StudySession.user_id == user_id, StudySession.is_active == True)  # noqa: E712
            .order_by(StudySession.started_at.desc())
            .limit(1)
        )

    def get_session_by_id(
        self, user_id: uuid.UUID, session_id: uuid.UUID
    ) -> Optional[StudySession]:
        return self.db.scalar(
            select(StudySession).where(
                StudySession.id == session_id, StudySession.user_id == user_id
            )
        )

    def list_completed_sessions_in_range(
        self, user_id: uuid.UUID, start_dt: datetime, end_dt: datetime
    ) -> List[StudySession]:
        return list(
            self.db.scalars(
                select(StudySession).where(
                    StudySession.user_id == user_id,
                    StudySession.started_at >= start_dt,
                    StudySession.started_at < end_dt,
                    StudySession.is_active == False,  # noqa: E712
                )
            )
        )

    def list_recent_sessions(self, user_id: uuid.UUID, limit: int = 30) -> List[StudySession]:
        return list(
            self.db.scalars(
                select(StudySession)
                .where(StudySession.user_id == user_id)
                .order_by(StudySession.started_at.desc())
                .limit(limit)
            )
        )

    def add_session(self, session: StudySession) -> StudySession:
        self.db.add(session)
        return session

    # ---- Daily Deliverables ----

    def list_deliverables_for_date(
        self, user_id: uuid.UUID, deliverable_date: date
    ) -> List[DailyDeliverable]:
        return list(
            self.db.scalars(
                select(DailyDeliverable)
                .where(
                    DailyDeliverable.user_id == user_id,
                    DailyDeliverable.deliverable_date == deliverable_date,
                )
                .order_by(DailyDeliverable.order_index.asc())
            )
        )

    def list_open_auto_deliverables_for_date(
        self, user_id: uuid.UUID, deliverable_date: date
    ) -> List[DailyDeliverable]:
        return list(
            self.db.scalars(
                select(DailyDeliverable).where(
                    DailyDeliverable.user_id == user_id,
                    DailyDeliverable.deliverable_date == deliverable_date,
                    DailyDeliverable.is_custom == False,  # noqa: E712
                    DailyDeliverable.is_completed == False,  # noqa: E712
                )
            )
        )

    def get_deliverable_by_id(
        self, user_id: uuid.UUID, deliverable_id: uuid.UUID
    ) -> Optional[DailyDeliverable]:
        return self.db.scalar(
            select(DailyDeliverable).where(
                DailyDeliverable.id == deliverable_id,
                DailyDeliverable.user_id == user_id,
            )
        )

    def add_deliverable(self, row: DailyDeliverable) -> DailyDeliverable:
        self.db.add(row)
        return row

    def delete_deliverable(self, row: DailyDeliverable) -> None:
        self.db.delete(row)

    # ---- Reminders & Notifications ----

    def has_reminder_rules(self, user_id: uuid.UUID) -> bool:
        return (
            self.db.scalar(
                select(ReminderRule.id).where(ReminderRule.user_id == user_id).limit(1)
            )
            is not None
        )

    def list_rules(
        self, user_id: uuid.UUID, enabled_only: bool = False
    ) -> List[ReminderRule]:
        stmt = select(ReminderRule).where(ReminderRule.user_id == user_id)
        if enabled_only:
            stmt = stmt.where(ReminderRule.is_enabled == True)  # noqa: E712
        return list(self.db.scalars(stmt.order_by(ReminderRule.reminder_time.asc())))

    def get_rule_by_id(
        self, user_id: uuid.UUID, rule_id: uuid.UUID
    ) -> Optional[ReminderRule]:
        return self.db.scalar(
            select(ReminderRule).where(
                ReminderRule.id == rule_id, ReminderRule.user_id == user_id
            )
        )

    def add_rule(self, rule: ReminderRule) -> ReminderRule:
        self.db.add(rule)
        return rule

    def delete_rule(self, rule: ReminderRule) -> None:
        self.db.delete(rule)

    def list_active_notifications(
        self, user_id: uuid.UUID, now: datetime, limit: int = 50
    ) -> List[Notification]:
        return list(
            self.db.scalars(
                select(Notification)
                .where(
                    Notification.user_id == user_id,
                    (Notification.snoozed_until == None) | (Notification.snoozed_until <= now),  # noqa: E711
                )
                .order_by(Notification.is_read.asc(), Notification.created_at.desc())
                .limit(limit)
            )
        )

    def list_unread_notifications(self, user_id: uuid.UUID) -> List[Notification]:
        return list(
            self.db.scalars(
                select(Notification).where(
                    Notification.user_id == user_id,
                    Notification.is_read == False,  # noqa: E712
                )
            )
        )

    def get_notification_by_id(
        self, user_id: uuid.UUID, notification_id: uuid.UUID
    ) -> Optional[Notification]:
        return self.db.scalar(
            select(Notification).where(
                Notification.id == notification_id, Notification.user_id == user_id
            )
        )

    def find_revision_notification_for_date(
        self, user_id: uuid.UUID, date_iso: str
    ) -> Optional[Notification]:
        return self.db.scalar(
            select(Notification).where(
                Notification.user_id == user_id,
                Notification.category == "revision",
                Notification.title.ilike(f"%{date_iso}%"),
            )
        )

    def add_notification(self, notification: Notification) -> Notification:
        self.db.add(notification)
        return notification

    def delete_all_notifications(self, user_id: uuid.UUID) -> int:
        res = self.db.execute(delete(Notification).where(Notification.user_id == user_id))
        return int(res.rowcount or 0)
