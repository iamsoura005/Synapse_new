"""
Agent Manager — high-level interface for agent operations.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.crud.agent_crud import get_agent_by_id, create_user_and_agent
from app.core.agent.agent_factory import AgentFactory, AgentRuntime
from app.schemas.agent_schema import AgentCreate, PersonalityProfile
from app.services.llm_service import LLMService


class AgentManager:

    @staticmethod
    async def get(db: AsyncSession, agent_id: int) -> AgentRuntime | None:
        """Load an agent from DB and wrap in AgentRuntime."""
        record = await get_agent_by_id(db, agent_id)
        if record is None:
            return None
        return AgentFactory.from_db(record)

    @staticmethod
    async def create(db: AsyncSession, data: AgentCreate) -> AgentRuntime:
        """Create a new user + agent and return the runtime object."""
        record = await create_user_and_agent(db, data)
        # Reload to get eagerly loaded user
        record = await get_agent_by_id(db, record.id)
        return AgentFactory.from_db(record)

    @staticmethod
    async def parse_intent(
        agent: AgentRuntime,
        raw_intent: str,
        llm: LLMService | None = None,
    ) -> dict:
        """
        Convert free-text user intent into a structured dict.
        Uses LLM if available, otherwise lightweight regex parsing.
        """
        if llm:
            prompt = (
                f"Extract structured intent from: '{raw_intent}'\n"
                f"Return JSON with keys: action, budget, topic.\n"
                f"Only reply with the JSON object, no explanation."
            )
            raw = await llm.generate(prompt)
            import json, re
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group())
                except Exception:
                    pass

        # Fallback: rule-based extraction
        import re
        budget_match = re.search(r"(\d+)", raw_intent)
        budget = float(budget_match.group(1)) if budget_match else agent.personality.budget
        return {
            "action": "negotiate",
            "budget": budget,
            "topic": raw_intent,
        }
