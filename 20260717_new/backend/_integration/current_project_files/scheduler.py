from apscheduler.schedulers.background import BackgroundScheduler

from app.backup_scheduler import backup_database
from app.core.config import settings
from app.oracle_sync import sync_oracle_data_job
from app.user_sync import sync_users_job
from app.NEW_Features_20260716.message_collector.jobs import collect_configured_sids_job


def build_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="Asia/Seoul")
    scheduler.add_job(
        sync_users_job,
        "interval",
        minutes=settings.user_sync_minutes,
        id="user_sync",
        replace_existing=True,
    )
    scheduler.add_job(
        sync_oracle_data_job,
        "interval",
        minutes=settings.oracle_sync_minutes,
        id="oracle_sync",
        replace_existing=True,
    )
    scheduler.add_job(
        backup_database,
        "cron",
        hour=settings.backup_hour,
        minute=0,
        id="database_backup",
        replace_existing=True,
    )
    if settings.new_collector_scheduler_enabled:
        scheduler.add_job(
            collect_configured_sids_job,
            "interval",
            minutes=settings.new_collector_window_minutes,
            id="new_message_collector",
            replace_existing=True,
            coalesce=True,
            max_instances=1,
            misfire_grace_time=60,
        )
    return scheduler
