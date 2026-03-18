"""
Seed script — creates 2 test users, 2 agents, and runs a demo negotiation.
Run: python scripts/seed_data.py
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.db.session import create_tables, AsyncSessionLocal
from app.db.crud.agent_crud import create_user_and_agent
from app.core.negotiation.engine import NegotiationEngine
from app.schemas.agent_schema import AgentCreate, PersonalityProfile


async def seed():
    await create_tables()
    async with AsyncSessionLocal() as db:
        print("🌱 Seeding users and agents…")

        agent_a = await create_user_and_agent(db, AgentCreate(
            name="Alice",
            telegram_id="@alice_tg",
            personality=PersonalityProfile(
                budget=500,
                food_pref="veg",
                flexibility=0.8,
                time_sensitivity=0.6,
                cuisine_pref=["Indian", "Italian"],
            )
        ))
        print(f"✅ Agent A created: id={agent_a.id} (Alice, veg, budget=500, flexible=0.8)")

        agent_b = await create_user_and_agent(db, AgentCreate(
            name="Bob",
            telegram_id="@bob_tg",
            personality=PersonalityProfile(
                budget=400,
                food_pref="non-veg",
                flexibility=0.5,
                time_sensitivity=0.9,
                cuisine_pref=["Chinese", "Fast Food"],
            )
        ))
        print(f"✅ Agent B created: id={agent_b.id} (Bob, non-veg, budget=400, flexible=0.5)")

        await db.commit()

        print("\n🤝 Running demo negotiation: 'Plan dinner under 450'…")
        result = await NegotiationEngine.start(db, agent_a.id, agent_b.id, "Plan dinner under 450")
        await db.commit()

        print("\n🎯 RESULT:")
        import json
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(seed())
