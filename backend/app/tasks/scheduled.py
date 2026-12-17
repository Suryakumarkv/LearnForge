"""Celery background tasks for scheduled reminders, GitHub sync, and weekly summaries."""

from sqlalchemy import select

from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.core.logging import get_logger
from app.models.notification import Notification
from app.models.user import User
from app.services.notification_service import NotificationService

logger = get_logger(__name__)


@celery_app.task(name="app.tasks.scheduled.dispatch_due_reminders")
def dispatch_due_reminders() -> int:
    """Evaluate and dispatch due study & revision reminders for all active users."""
    dispatched = 0
    with SessionLocal() as db:
        users = list(db.scalars(select(User).where(User.is_active == True)))  # noqa: E712
        svc = NotificationService(db)
        for user in users:
            created = svc.evaluate_due_reminders(user.id)
            dispatched += len(created)
    logger.info("Evaluated reminders; dispatched=%d", dispatched)
    return dispatched


@celery_app.task(name="app.tasks.scheduled.sync_all_github_accounts")
def sync_all_github_accounts() -> int:
    """Periodically synchronize connected GitHub repositories and push events."""
    from app.models.github import GitHubAccount
    from app.services.github_service import GitHubService

    synced = 0
    with SessionLocal() as db:
        accounts = list(db.scalars(select(GitHubAccount)))
        svc = GitHubService(db)
        for acc in accounts:
            try:
                svc.sync_account(acc.user_id)
                synced += 1
            except Exception:
                logger.exception("GitHub sync failed for user_id=%s", acc.user_id)
    return synced


@celery_app.task(name="app.tasks.scheduled.generate_weekly_summaries")
def generate_weekly_summaries() -> int:
    """Generate weekly progress summary notifications."""
    created = 0
    with SessionLocal() as db:
        users = list(db.scalars(select(User).where(User.is_active == True)))  # noqa: E712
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
