"""Celery application and Beat schedule supporting Upstash TLS (rediss://) and retries."""

import ssl

from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

broker_url = settings.effective_celery_broker_url
result_backend = settings.effective_celery_result_backend

celery_app = Celery(
    "learnforge",
    broker=broker_url,
    backend=result_backend,
    include=["app.tasks.scheduled"],
)

conf_updates: dict = {
    "timezone": "Asia/Kolkata",
    "enable_utc": True,
    "task_serializer": "json",
    "accept_content": ["json"],
    "result_serializer": "json",
    "broker_connection_retry_on_startup": True,
    "task_acks_late": True,
    "task_reject_on_worker_lost": True,
    "worker_prefetch_multiplier": 1,
    "broker_transport_options": {
        "visibility_timeout": 3600,
        "health_check_interval": 30,
    },
    "beat_schedule": {
        "dispatch-due-reminders": {
            "task": "app.tasks.scheduled.dispatch_due_reminders",
            "schedule": crontab(minute="*/5"),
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
}

if broker_url.startswith("rediss://"):
    conf_updates["broker_use_ssl"] = {"ssl_cert_reqs": ssl.CERT_REQUIRED}
if result_backend.startswith("rediss://"):
    conf_updates["redis_backend_use_ssl"] = {"ssl_cert_reqs": ssl.CERT_REQUIRED}

celery_app.conf.update(**conf_updates)
