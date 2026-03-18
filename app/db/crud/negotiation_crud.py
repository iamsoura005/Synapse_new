from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.db.models import Negotiation, NegotiationRound, NegotiationStatus
from typing import Any


async def create_negotiation(
    db: AsyncSession,
    agent_a_id: int,
    agent_b_id: int,
    intent: str,
) -> Negotiation:
    """Initialise a new negotiation in IDLE state."""
    negotiation = Negotiation(
        agent_a_id=agent_a_id,
        agent_b_id=agent_b_id,
        intent=intent,
        status=NegotiationStatus.IDLE,
    )
    db.add(negotiation)
    await db.flush()
    await db.refresh(negotiation)
    return negotiation


async def get_negotiation(db: AsyncSession, negotiation_id: int) -> Negotiation | None:
    """Load a negotiation with all its rounds."""
    result = await db.execute(
        select(Negotiation)
        .options(selectinload(Negotiation.rounds))
        .where(Negotiation.id == negotiation_id)
    )
    return result.scalar_one_or_none()


async def add_round(
    db: AsyncSession,
    negotiation_id: int,
    agent_id: int,
    offer: dict[str, Any],
    round_no: int,
) -> NegotiationRound:
    """Append a new round to a negotiation."""
    round_ = NegotiationRound(
        negotiation_id=negotiation_id,
        agent_id=agent_id,
        offer_json=offer,
        round_no=round_no,
    )
    db.add(round_)
    await db.flush()
    await db.refresh(round_)
    return round_


async def update_negotiation_status(
    db: AsyncSession,
    negotiation_id: int,
    status: NegotiationStatus,
    result: dict[str, Any] | None = None,
    proof_hash: str | None = None,
) -> Negotiation | None:
    """Update status (and optionally the final result) of a negotiation."""
    neg = await get_negotiation(db, negotiation_id)
    if neg is None:
        return None
    neg.status = status
    if result is not None:
        neg.result_json = result
    if proof_hash is not None:
        neg.proof_hash = proof_hash
    await db.flush()
    await db.refresh(neg)
    return neg


async def list_negotiations_for_agent(
    db: AsyncSession, agent_id: int, limit: int = 20
) -> list[Negotiation]:
    """Return recent negotiations involving an agent (as A or B)."""
    result = await db.execute(
        select(Negotiation)
        .where(
            (Negotiation.agent_a_id == agent_id) | (Negotiation.agent_b_id == agent_id)
        )
        .order_by(Negotiation.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())
