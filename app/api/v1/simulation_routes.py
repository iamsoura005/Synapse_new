from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db
from app.schemas.negotiation_schema import SimulationRequest, SimulationResult
from app.core.simulation.simulator import SimulationEngine
from app.core.personality.profile_manager import ProfileManager

router = APIRouter(prefix="/simulate", tags=["Simulation"])


@router.post("/", response_model=SimulationResult)
async def run_simulation(
    data: SimulationRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Run pre-negotiation simulation for two agents and a given intent.
    Returns a ranked list of options and the best starting point.
    """
    profile_a = await ProfileManager.load(db, data.agent_a_id)
    profile_b = await ProfileManager.load(db, data.agent_b_id)

    if profile_a is None:
        raise HTTPException(status_code=404, detail=f"Agent {data.agent_a_id} not found")
    if profile_b is None:
        raise HTTPException(status_code=404, detail=f"Agent {data.agent_b_id} not found")

    result = SimulationEngine.run(profile_a, profile_b, data.intent)
    return result
