"""
Negotiation background worker — runs full negotiation pipeline
outside of an HTTP request lifecycle.
"""
from app.db.session import AsyncSessionLocal
from app.core.negotiation.engine import NegotiationEngine
from app.db.crud.negotiation_crud import update_negotiation_status
from app.db.models import NegotiationStatus
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def run_negotiation_background(
    negotiation_id: int,
    agent_a_id: int,
    agent_b_id: int,
    intent: str,
) -> None:
    """
    Background task: orchestrates the full negotiation in a separate DB session.
    Called by FastAPI BackgroundTasks after /negotiations/ POST.
    """
    async with AsyncSessionLocal() as db:
        try:
            result = await NegotiationEngine.start(db, agent_a_id, agent_b_id, intent)
            await db.commit()
            logger.info(f"[worker] Negotiation {negotiation_id} completed: {result}")
        except Exception as exc:
            await db.rollback()
            await update_negotiation_status(db, negotiation_id, NegotiationStatus.FAILED)
            await db.commit()
            logger.error(f"[worker] Negotiation {negotiation_id} errored: {exc}")
