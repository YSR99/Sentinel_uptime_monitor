from celery import shared_task
import logging

from app.db.database import SessionLocal
from app.services.scheduler_service import scan_due_monitors
logger = logging.getLogger(__name__)


@shared_task
def scan_monitors_task():

    db = SessionLocal()

    try:

        scheduled_count = scan_due_monitors(db)

        logger.info(f"Scheduled {scheduled_count} monitors")

    finally:

        db.close()