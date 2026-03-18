from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
import redis.asyncio as aioredis
from app.config import settings

# ── Database session dependency ──────────────────────────────────────────────

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yields an async SQLAlchemy session, auto-closes on exit."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ── Redis client dependency ──────────────────────────────────────────────────

_redis_client = None

async def get_redis():
    """Returns None as Redis is disabled for local native running."""
    return None
