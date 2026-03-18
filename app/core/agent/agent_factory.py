"""
Agent Factory — constructs runtime Agent objects from DB records.
"""
from dataclasses import dataclass
from app.schemas.agent_schema import PersonalityProfile


@dataclass
class AgentRuntime:
    """Lightweight runtime representation of an agent."""
    agent_id: int
    user_id: int
    user_name: str
    personality: PersonalityProfile


class AgentFactory:
    @staticmethod
    def from_db(agent_db_record) -> AgentRuntime:
        """Build an AgentRuntime from a SQLAlchemy Agent ORM row."""
        return AgentRuntime(
            agent_id=agent_db_record.id,
            user_id=agent_db_record.user_id,
            user_name=agent_db_record.user.name if agent_db_record.user else "Unknown",
            personality=PersonalityProfile(**agent_db_record.personality_json),
        )
