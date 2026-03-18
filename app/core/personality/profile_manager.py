from sqlalchemy.ext.asyncio import AsyncSession
from app.db.crud.agent_crud import get_agent_by_id, update_personality
from app.schemas.agent_schema import PersonalityProfile


class ProfileManager:
    """Load and persist agent personality profiles."""

    @staticmethod
    async def load(db: AsyncSession, agent_id: int) -> PersonalityProfile | None:
        agent = await get_agent_by_id(db, agent_id)
        if agent is None:
            return None
        return PersonalityProfile(**agent.personality_json)

    @staticmethod
    async def save(
        db: AsyncSession, agent_id: int, profile: PersonalityProfile
    ) -> PersonalityProfile | None:
        agent = await update_personality(db, agent_id, profile)
        if agent is None:
            return None
        return PersonalityProfile(**agent.personality_json)
