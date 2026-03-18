"""
Simulation background worker — pre-runs simulation when a user sends intent.
"""
from app.db.session import AsyncSessionLocal
from app.core.simulation.simulator import SimulationEngine
from app.core.personality.profile_manager import ProfileManager
from app.utils.logger import get_logger
import json

logger = get_logger(__name__)


async def run_simulation_background(
    agent_a_id: int,
    agent_b_id: int,
    intent: str,
    redis_client=None,
) -> None:
    """
    Pre-compute simulation results and cache them in Redis under key
    'sim:{agent_a_id}:{agent_b_id}' for fast retrieval during negotiation.
    """
    async with AsyncSessionLocal() as db:
        profile_a = await ProfileManager.load(db, agent_a_id)
        profile_b = await ProfileManager.load(db, agent_b_id)

    if profile_a is None or profile_b is None:
        logger.warning(f"[sim-worker] Agent profiles not found for {agent_a_id}/{agent_b_id}")
        return

    result = SimulationEngine.run(profile_a, profile_b, intent)
    logger.info(f"[sim-worker] Pre-sim done: best={result.best_option.label}")

    if redis_client:
        cache_key = f"sim:{agent_a_id}:{agent_b_id}"
        await redis_client.setex(
            cache_key,
            300,  # TTL: 5 minutes
            result.model_dump_json(),
        )
        logger.debug(f"[sim-worker] Cached under key '{cache_key}'")
