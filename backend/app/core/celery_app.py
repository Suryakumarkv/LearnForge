"""Celery application and Beat schedule for background reminders and GitHub sync."""

from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "learnforge",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.scheduled"],
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    beat_schedule={
        "dispatch-due-reminders-every-minute": {
            "task": "app.tasks.scheduled.dispatch_due_reminders",
            "schedule": crontab(minute="*"),
        },
        "sync-github-activity-every-30-minutes": {
            "task": "app.tasks.scheduled.sync_all_github_accounts",
            "schedule": crontab(minute="*/30"),
        },
        "generate-weekly-summary-sundays": {
            "task": "app.tasks.scheduled.generate_weekly_summaries",
            "schedule": crontab(hour=20, minute=0, day_of_week="sun"),
        },
    },
)
