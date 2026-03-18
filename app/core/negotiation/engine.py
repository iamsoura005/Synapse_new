"""
Negotiation Engine — orchestrates the full 2-agent negotiation flow.

Flow:
  1. Load personality profiles
  2. Run simulation → get best starting option
  3. Agents take turns making / accepting offers (max MAX_ROUNDS)
  4. Finalize result, hash it, persist to DB
"""
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.personality.profile_manager import ProfileManager
from app.core.simulation.simulator import SimulationEngine
from app.core.negotiation.state_machine import StateMachine, NegotiationState
from app.core.negotiation.strategy import NegotiationStrategy
from app.core.memory.memory_store import MemoryStore
from app.core.personality.updater import PersonalityUpdater
from app.db.crud.negotiation_crud import (
    get_negotiation,
    add_round,
    update_negotiation_status,
    create_negotiation,
)
from app.db.models import NegotiationStatus
from app.schemas.negotiation_schema import FinalDecision, OfferSchema
from app.utils.hashing import hash_decision
from app.utils.logger import get_logger

logger = get_logger(__name__)

MAX_ROUNDS = 5


class NegotiationEngine:

    @staticmethod
    async def start(
        db: AsyncSession,
        agent_a_id: int,
        agent_b_id: int,
        intent: str,
    ) -> dict:
        """
        Runs the complete negotiation pipeline end-to-end and returns a FinalDecision.
        This is the main entry point called by the worker or route handler.
        """
        # ── 1. Load personalities ────────────────────────────────────────────
        profile_a = await ProfileManager.load(db, agent_a_id)
        profile_b = await ProfileManager.load(db, agent_b_id)

        if profile_a is None or profile_b is None:
            raise ValueError("One or both agents not found.")

        # ── 2. Create DB record ──────────────────────────────────────────────
        negotiation = await create_negotiation(db, agent_a_id, agent_b_id, intent)
        neg_id = negotiation.id
        sm = StateMachine()

        # ── 3. Simulate ──────────────────────────────────────────────────────
        sm.transition(NegotiationState.SIMULATING)
        await update_negotiation_status(db, neg_id, NegotiationStatus.SIMULATING)

        sim_result = SimulationEngine.run(profile_a, profile_b, intent)
        best = sim_result.best_option
        logger.info(f"[neg={neg_id}] Simulation done. Best: {best.label} (score={best.score})")

        # ── 4. Negotiate ─────────────────────────────────────────────────────
        sm.transition(NegotiationState.NEGOTIATING)
        await update_negotiation_status(db, neg_id, NegotiationStatus.NEGOTIATING)

        strategy_a = NegotiationStrategy(profile_a)
        strategy_b = NegotiationStrategy(profile_b)

        last_offer: OfferSchema | None = None
        final_offer: OfferSchema | None = None
        agreed = False

        for round_no in range(1, MAX_ROUNDS + 1):
            # Agent A makes offer
            offer_a = strategy_a.make_offer(best, round_no, last_offer)
            await add_round(db, neg_id, agent_a_id, offer_a.model_dump(), round_no)
            logger.debug(f"[neg={neg_id}] Round {round_no} A offer: {offer_a.label}")

            if strategy_b.should_accept(offer_a):
                final_offer = offer_a
                agreed = True
                break

            # Agent B counter-offers
            offer_b = strategy_b.make_offer(best, round_no, offer_a)
            await add_round(db, neg_id, agent_b_id, offer_b.model_dump(), round_no)
            logger.debug(f"[neg={neg_id}] Round {round_no} B counter: {offer_b.label}")

            if strategy_a.should_accept(offer_b):
                final_offer = offer_b
                agreed = True
                break

            last_offer = offer_b

        # ── 5. Finalise ──────────────────────────────────────────────────────
        if agreed and final_offer:
            sm.transition(NegotiationState.AGREED)
            result = {
                "decision": final_offer.label,
                "split": final_offer.cost_split,
                "confidence": round(
                    (final_offer.satisfaction + best.score) / 2, 3
                ),
                "rounds_taken": round_no,
            }
            proof = hash_decision(result)
            await update_negotiation_status(
                db, neg_id, NegotiationStatus.AGREED, result=result, proof_hash=proof
            )

            # Update personalities
            await PersonalityUpdater.update_after_negotiation(
                db, agent_a_id,
                concession_made=final_offer.concession,
                satisfaction=final_offer.satisfaction,
            )
            await PersonalityUpdater.update_after_negotiation(
                db, agent_b_id,
                concession_made=final_offer.concession,
                satisfaction=final_offer.satisfaction,
            )

            # Save memory
            summary = (
                f"Negotiation #{neg_id}: Intent='{intent}', "
                f"Decision='{final_offer.label}', "
                f"Split={final_offer.cost_split}, Rounds={round_no}"
            )
            await MemoryStore.log(db, agent_a_id, summary, tags=["agreed"])
            await MemoryStore.log(db, agent_b_id, summary, tags=["agreed"])

            logger.info(f"[neg={neg_id}] AGREED: {result}")
            return FinalDecision(
                negotiation_id=neg_id,
                decision=result["decision"],
                split=result["split"],
                confidence=result["confidence"],
                proof_hash=proof,
                summary=summary,
            ).model_dump()

        else:
            sm.transition(NegotiationState.FAILED)
            await update_negotiation_status(db, neg_id, NegotiationStatus.FAILED)
            logger.warning(f"[neg={neg_id}] FAILED after {MAX_ROUNDS} rounds")
            return {"negotiation_id": neg_id, "status": "failed", "reason": "Max rounds reached without agreement"}
