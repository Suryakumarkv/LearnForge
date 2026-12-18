"""Celery background tasks with retry policies, failure logging, and lock deduplication."""

from app.core.celery_app import celery_app
from app.tasks.jobs import (
    run_due_reminders_job,
    run_github_sync_job,
    run_weekly_summary_job,
)


@celery_app.task(
    name="app.tasks.scheduled.dispatch_due_reminders",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=300,
    retry_jitter=True,
    max_retries=3,
)
def dispatch_due_reminders() -> int:
    return run_due_reminders_job()


@celery_app.task(
    name="app.tasks.scheduled.sync_all_github_accounts",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=600,
    retry_jitter=True,
    max_retries=3,
)
def sync_all_github_accounts() -> int:
    return run_github_sync_job()


@celery_app.task(
    name="app.tasks.scheduled.generate_weekly_summaries",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=600,
    retry_jitter=True,
    max_retries=3,
)
def generate_weekly_summaries() -> int:
    return run_weekly_summary_job()
