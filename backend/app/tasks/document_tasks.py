"""Celery background task for asynchronous multi-agent document processing."""

from app.database.session import SessionLocal
from app.services.analysis_service import AnalysisService
from app.tasks.celery_app import celery_app
from app.utils.logger import get_logger

logger = get_logger(__name__)


@celery_app.task(bind=True, max_retries=3)
def process_document_task(self, document_id: int, user_id: int) -> dict:
    """Run full 6-agent analysis asynchronously in a Celery worker."""
    db = SessionLocal()
    try:
        logger.info("Celery worker starting analysis for document_id=%d", document_id)
        service = AnalysisService(db)
        result = service.run_multi_agent_analysis(document_id=document_id, user_id=user_id)
        return {"status": "completed", "document_id": document_id, "analysis_id": result.id}
    except Exception as exc:
        logger.error("Celery task failed for document_id=%d: %s", document_id, exc)
        raise self.retry(exc=exc, countdown=30 * (2 ** self.request.retries))
    finally:
        db.close()
