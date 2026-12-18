"""Internal cron trigger endpoint for serverless/Render Cron fallback scheduling."""

import hmac
from typing import Optional

from fastapi import APIRouter, Header, HTTPException, Query, status

from app.core.config import get_settings
from app.tasks.jobs import (
    run_due_reminders_job,
    run_github_sync_job,
    run_weekly_summary_job,
)

router = APIRouter(prefix="/api/internal", tags=["Internal"])


@router.post("/cron/tick")
def trigger_scheduled_tick(
    include_github_sync: bool = Query(default=False),
    include_weekly_summary: bool = Query(default=False),
    x_cron_secret: Optional[str] = Header(default=None),
):
    """Run scheduled reminder and optional sync jobs via Render Cron or GitHub Actions."""
    settings = get_settings()
    if not settings.cron_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CRON_SECRET is not configured.",
        )
    if not x_cron_secret or not hmac.compare_digest(x_cron_secret, settings.cron_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid cron secret.",
        )

    reminders = run_due_reminders_job()
    synced = run_github_sync_job() if include_github_sync else 0
    weekly = run_weekly_summary_job() if include_weekly_summary else 0
    return {
        "status": "ok",
        "reminders_dispatched": reminders,
        "github_accounts_synced": synced,
        "weekly_summaries_created": weekly,
    }
