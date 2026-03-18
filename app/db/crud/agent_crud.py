from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.db.models import Agent, User
from app.schemas.agent_schema import AgentCreate, PersonalityProfile


async def create_user_and_agent(db: AsyncSession, data: AgentCreate) -> Agent:
    """Create a new user with an associated agent."""
    user = User(name=data.name, telegram_id=data.telegram_id)
    db.add(user)
    await db.flush()

    agent = Agent(
        user_id=user.id,
        personality_json=data.personality.model_dump(),
    )
    db.add(agent)
    await db.flush()
    await db.refresh(agent)
    return agent


async def get_agent_by_id(db: AsyncSession, agent_id: int) -> Agent | None:
    """Load an agent along with its user."""
    result = await db.execute(
        select(Agent)
        .options(selectinload(Agent.user))
        .where(Agent.id == agent_id)
    )
    return result.scalar_one_or_none()


async def get_agent_by_user_id(db: AsyncSession, user_id: int) -> Agent | None:
    """Load an agent by user ID."""
    result = await db.execute(
        select(Agent).where(Agent.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def update_personality(
    db: AsyncSession, agent_id: int, personality: PersonalityProfile
) -> Agent | None:
    """Overwrite the personality JSON blob of an agent."""
    agent = await get_agent_by_id(db, agent_id)
    if agent is None:
        return None
    agent.personality_json = personality.model_dump()
    await db.flush()
    await db.refresh(agent)
    return agent
