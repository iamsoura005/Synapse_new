"""
Memory Store — persists negotiation summaries and behavioral insights for each agent.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import MemoryLog


class MemoryStore:

    @staticmethod
    async def log(
        db: AsyncSession,
        agent_id: int,
        summary: str,
        tags: list[str] | None = None,
    ) -> MemoryLog:
        entry = MemoryLog(
            agent_id=agent_id,
            summary=summary,
            context_tags=tags or [],
        )
        db.add(entry)
        await db.flush()
        await db.refresh(entry)
        return entry

    @staticmethod
    async def get_history(
        db: AsyncSession, agent_id: int, limit: int = 10
    ) -> list[MemoryLog]:
        result = await db.execute(
            select(MemoryLog)
            .where(MemoryLog.agent_id == agent_id)
            .order_by(MemoryLog.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_behavioral_insights(
        db: AsyncSession, agent_id: int
    ) -> dict:
        """
        Simple pattern: count how often each tag appears across memory logs.
        Returns a dict like {'agreed': 5, 'food_flexible': 2}
        """
        logs = await MemoryStore.get_history(db, agent_id, limit=50)
        tag_counts: dict[str, int] = {}
        for log in logs:
            for tag in (log.context_tags or []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        return {
            "total_negotiations": len(logs),
            "tag_frequency": tag_counts,
        }
