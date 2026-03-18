from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db
from app.schemas.negotiation_schema import (
    NegotiationCreate, NegotiationRead, FinalDecision, NegotiationStatusEnum,
    NegotiationRoundSchema, OfferSchema
)
from app.db.crud.negotiation_crud import (
    get_negotiation, list_negotiations_for_agent
)
from app.core.negotiation.engine import NegotiationEngine
from app.workers.negotiation_worker import run_negotiation_background

router = APIRouter(prefix="/negotiations", tags=["Negotiations"])


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
async def start_negotiation(
    data: NegotiationCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Start a negotiation between two agents asynchronously.
    The negotiation runs in the background; poll /result for the outcome.
    """
    from app.db.crud.negotiation_crud import create_negotiation
    negotiation = await create_negotiation(db, data.agent_a_id, data.agent_b_id, data.intent)

    background_tasks.add_task(
        run_negotiation_background,
        negotiation_id=negotiation.id,
        agent_a_id=data.agent_a_id,
        agent_b_id=data.agent_b_id,
        intent=data.intent,
    )
    return {
        "negotiation_id": negotiation.id,
        "status": "accepted",
        "message": "Negotiation started. Use GET /negotiations/{id}/result to check the outcome.",
    }


@router.post("/run", response_model=FinalDecision)
async def run_negotiation_sync(
    data: NegotiationCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Run negotiation synchronously and return the final decision immediately.
    Ideal for demos and testing.
    """
    result = await NegotiationEngine.start(db, data.agent_a_id, data.agent_b_id, data.intent)
    if result.get("status") == "failed":
        raise HTTPException(status_code=409, detail="Negotiation failed — agents could not agree.")
    return result


@router.get("/{negotiation_id}", response_model=NegotiationRead)
async def get_negotiation_status(negotiation_id: int, db: AsyncSession = Depends(get_db)):
    """Get current status and all rounds of a negotiation."""
    neg = await get_negotiation(db, negotiation_id)
    if neg is None:
        raise HTTPException(status_code=404, detail="Negotiation not found")

    rounds = [
        NegotiationRoundSchema(
            round_no=r.round_no,
            agent_id=r.agent_id,
            offer=OfferSchema(**r.offer_json),
        )
        for r in sorted(neg.rounds, key=lambda r: (r.round_no, r.id))
    ]
    return NegotiationRead(
        id=neg.id,
        agent_a_id=neg.agent_a_id,
        agent_b_id=neg.agent_b_id,
        intent=neg.intent,
        status=NegotiationStatusEnum(neg.status.value),
        rounds=rounds,
        result=neg.result_json,
        proof_hash=neg.proof_hash,
    )


@router.get("/{negotiation_id}/result")
async def get_result(negotiation_id: int, db: AsyncSession = Depends(get_db)):
    """Poll for the final negotiation result."""
    neg = await get_negotiation(db, negotiation_id)
    if neg is None:
        raise HTTPException(status_code=404, detail="Negotiation not found")
    if neg.status.value in ("idle", "simulating", "negotiating"):
        return {"status": neg.status.value, "message": "Negotiation still in progress…"}
    if neg.status.value == "failed":
        return {"status": "failed", "message": "Agents could not reach agreement."}
    return {
        "status": "agreed",
        "result": neg.result_json,
        "proof_hash": neg.proof_hash,
    }


@router.get("/agent/{agent_id}/history")
async def negotiation_history(agent_id: int, db: AsyncSession = Depends(get_db)):
    """List recent negotiations for an agent."""
    negotiations = await list_negotiations_for_agent(db, agent_id)
    return [
        {"id": n.id, "intent": n.intent, "status": n.status.value, "result": n.result_json}
        for n in negotiations
    ]
