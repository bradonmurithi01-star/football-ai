from celery.signals import task_failure, task_success, task_retry
from app.database import SessionLocal
from app.models import FailedTask
import logging

logger = logging.getLogger(__name__)

@task_failure.connect
def handle_task_failure(sender=None, task_id=None, exception=None, 
                        args=None, kwargs=None, einfo=None, **kw):
    """Log failed tasks to database (dead letter queue)"""
    db = SessionLocal()
    try:
        failed_task = FailedTask(
            task_id=task_id,
            task_name=sender.name if sender else "unknown",
            exception=str(exception),
            args=str(args)[:1000],  # Truncate to avoid overflow
            kwargs=str(kwargs)[:1000],
            traceback=str(einfo) if einfo else None
        )
        db.add(failed_task)
        db.commit()
        logger.error(f"Task failed: {sender.name} ({task_id}) - {exception}")
    except Exception as e:
        logger.critical(f"Failed to log task failure: {e}")
        db.rollback()
    finally:
        db.close()

@task_success.connect
def handle_task_success(sender=None, task_id=None, **kw):
    """Log successful tasks (optional)"""
    logger.info(f"Task succeeded: {sender.name} ({task_id})")

@task_retry.connect
def handle_task_retry(sender=None, task_id=None, reason=None, **kw):
    """Log task retries"""
    logger.warning(f"Task retrying: {sender.name} ({task_id}) - {reason}")