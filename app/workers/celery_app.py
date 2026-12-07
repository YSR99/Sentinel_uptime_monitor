from celery import Celery
from app.core.config import settings


REDIS_URL = settings.REDIS_URL

celery = Celery(
    "sentinel",
    broker=REDIS_URL,
    backend=REDIS_URL
)


celery.conf.timezone = "UTC"


celery.conf.beat_schedule = {
    "scan-monitors-every-10-seconds": {
        "task": "app.workers.beat_tasks.scan_monitors_task",
        "schedule": 10.0,
    }
}


import app.workers.tasks
import app.workers.beat_tasks 