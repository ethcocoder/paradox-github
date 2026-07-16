"""
Celery configuration for background task processing.
Handles repository cloning, metadata sync, and scheduled jobs.
"""

from celery import Celery
from celery.schedules import crontab
from config import settings
import os

# Create Celery app
celery_app = Celery(
    "github_backup",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes hard limit
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Configure periodic tasks (Celery Beat)
celery_app.conf.beat_schedule = {
    "sync-all-repositories-every-6-hours": {
        "task": "tasks.sync_all_repositories",
        "schedule": crontab(minute=0, hour="*/6"),  # Every 6 hours
        "options": {"queue": "default"}
    },
    "cleanup-old-sync-logs-daily": {
        "task": "tasks.cleanup_old_sync_logs",
        "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM UTC
        "options": {"queue": "default"}
    },
}

# Task routing
celery_app.conf.task_routes = {
    "tasks.sync_repository_clone": {"queue": "sync"},
    "tasks.sync_repository_metadata": {"queue": "sync"},
    "tasks.sync_all_repositories": {"queue": "sync"},
}

if __name__ == "__main__":
    celery_app.start()
