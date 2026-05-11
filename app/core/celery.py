from celery import Celery
from celery.schedules import crontab
from app.core.config import Config
from app.core.logging import setup_logging
import logging

setup_logging(log_level=Config.LOG_LEVEL, json_format=True)
logger = logging.getLogger(__name__)

celery_app = Celery(
    "football_ai",
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,
    task_soft_time_limit=25 * 60,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_routes={
        'app.tasks.pre_match_tasks.*': {'queue': 'pre_match'},
        'app.tasks.live_collection.*': {'queue': 'live_monitor'},
        'app.tasks.scheduler.weekly_retrain': {'queue': 'learning'},
    }
)

celery_app.conf.beat_schedule = {
    # Pre‑match: fetch upcoming matches & make predictions every 15 minutes
    'pre-match-fetch-predict': {
        'task': 'app.tasks.pre_match_tasks.fetch_upcoming_and_predict',
        'schedule': crontab(minute='*/15'),
    },
    # Live monitor: check status of all live matches every 5 minutes
    'live-monitor': {
        'task': 'app.tasks.live_collection.monitor_live_matches_grouped',
        'schedule': 300.0,   # 5 minutes
    },
    # Weekly retraining: every Sunday 02:00 UTC
    'weekly-learning': {
        'task': 'app.tasks.scheduler.weekly_retrain',
        'schedule': crontab(day_of_week='sunday', hour=2, minute=0),
    }
}

# Auto‑discover tasks (include your existing task modules)
celery_app.autodiscover_tasks([
    'app.tasks.collection_tasks',
    'app.tasks.live_collection',
    'app.tasks.scheduler',
    'app.tasks.midnight_collection',
    'app.tasks.pre_match_tasks',   # new
])

logger.info("Celery configured with pre‑match, live monitor, weekly learning")