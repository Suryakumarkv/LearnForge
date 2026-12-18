"""Celery-free scheduled job implementations shared by Celery Beat and HTTP cron fallback."""

from datetime import datetime, timezone

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.logging import get_logger
from app.core.redis_client import cache
from app.models.notification import Notification
from app.models.user import User
from app.services.notification_service import NotificationService

logger = get_logger(__name__)


def run_due_reminders_job() -> int:
    """Evaluate due study and revision reminders once per minute window across workers."""
    bucket = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    if not cache.acquire_lock(f"lock:reminders:{bucket}", ttl_seconds=50):
        logger.info("Skipping duplicate reminder execution for bucket=%s", bucket)
        return 0

    dispatched = 0
    with SessionLocal() as db:
        users = list(db.scalars(select(User).where(User.is_active == True)))
        svc = NotificationService(db)
        for user in users:
            try:
                created = svc.evaluate_due_reminders(user.id)
                dispatched += len(created)
            except Exception:
                logger.exception("Reminder evaluation failed for user_id=%s", user.id)
    logger.info("Evaluated reminders; dispatched=%d", dispatched)
    return dispatched


def run_github_sync_job() -> int:
    """Synchronize connected GitHub accounts safely with per-user isolation."""
    from app.models.github import GitHubAccount
    from app.services.github_service import GitHubService

    bucket = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")[:11]
    if not cache.acquire_lock(f"lock:github_sync:{bucket}", ttl_seconds=300):
        logger.info("Skipping duplicate GitHub sync batch for bucket=%s", bucket)
        return 0

    synced = 0
    with SessionLocal() as db:
        accounts = list(db.scalars(select(GitHubAccount)))
        svc = GitHubService(db)
        for acc in accounts:
            try:
                svc.sync_account(acc.user_id)
                synced += 1
            except Exception as exc:
                logger.warning("GitHub sync issue for user_id=%s: %s", acc.user_id, str(exc))
    return synced


def run_weekly_summary_job() -> int:
    """Generate weekly progress summary notifications once per ISO week."""
    iso_week = datetime.now(timezone.utc).strftime("%Y-W%W")
    if not cache.acquire_lock(f"lock:weekly_summary:{iso_week}", ttl_seconds=3600):
        return 0

    created = 0
    with SessionLocal() as db:
        users = list(db.scalars(select(User).where(User.is_active == True)))
        for user in users:
            db.add(
                Notification(
                    user_id=user.id,
                    category="summary",
                    title="Weekly LearnForge Progress Summary Ready",
                    message="Review your weekly study hours, DSA solve rate, and GitHub commits in Analytics.",
                    action_url="/analytics",
                )
            )
            created += 1
        db.commit()
    return created
