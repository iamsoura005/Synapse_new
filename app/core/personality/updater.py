from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.agent_schema import PersonalityProfile
from app.core.personality.profile_manager import ProfileManager


class PersonalityUpdater:
    """
    Adjusts an agent's personality profile after a negotiation completes.
    Rules:
      - If the agent made high concessions → slightly increase flexibility
      - If satisfaction was low → decrease flexibility on the compromised axis
    """

    FLEXIBILITY_NUDGE = 0.05

    @classmethod
    async def update_after_negotiation(
        cls,
        db: AsyncSession,
        agent_id: int,
        concession_made: float,
        satisfaction: float,
    ) -> PersonalityProfile | None:
        profile = await ProfileManager.load(db, agent_id)
        if profile is None:
            return None

        # If agent conceded a lot, reward them by noting they are more flexible
        if concession_made > 0.4:
            profile.flexibility = min(1.0, profile.flexibility + cls.FLEXIBILITY_NUDGE)
        # If satisfaction was poor despite concessions, tighten flexibility
        elif satisfaction < 0.4:
            profile.flexibility = max(0.0, profile.flexibility - cls.FLEXIBILITY_NUDGE)

        return await ProfileManager.save(db, agent_id, profile)
