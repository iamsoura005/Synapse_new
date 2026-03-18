from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db
from app.schemas.agent_schema import AgentCreate, AgentRead, AgentPersonalityUpdate
from app.core.agent.agent_manager import AgentManager
from app.db.crud.agent_crud import update_personality, get_agent_by_id
from app.core.memory.memory_store import MemoryStore

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.post("/", response_model=AgentRead, status_code=status.HTTP_201_CREATED)
async def create_agent(data: AgentCreate, db: AsyncSession = Depends(get_db)):
    """Create a new user and their negotiation agent."""
    runtime = await AgentManager.create(db, data)
    return AgentRead(
        id=runtime.agent_id,
        user_id=runtime.user_id,
        personality=runtime.personality,
    )


@router.get("/{agent_id}", response_model=AgentRead)
async def get_agent(agent_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieve an agent by ID."""
    runtime = await AgentManager.get(db, agent_id)
    if runtime is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return AgentRead(
        id=runtime.agent_id,
        user_id=runtime.user_id,
        personality=runtime.personality,
    )


@router.put("/{agent_id}/personality", response_model=AgentRead)
async def update_agent_personality(
    agent_id: int,
    body: AgentPersonalityUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update an agent's personality profile."""
    updated = await update_personality(db, agent_id, body.personality)
    if updated is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    record = await get_agent_by_id(db, agent_id)
    runtime = await AgentManager.get(db, agent_id)
    return AgentRead(
        id=runtime.agent_id,
        user_id=runtime.user_id,
        personality=runtime.personality,
    )


@router.get("/{agent_id}/memory")
async def get_agent_memory(agent_id: int, db: AsyncSession = Depends(get_db)):
    """Return behavioral memory logs and insights for an agent."""
    logs = await MemoryStore.get_history(db, agent_id)
    insights = await MemoryStore.get_behavioral_insights(db, agent_id)
    return {
        "agent_id": agent_id,
        "insights": insights,
        "recent_logs": [
            {"summary": l.summary, "tags": l.context_tags, "at": l.created_at}
            for l in logs
        ],
    }
