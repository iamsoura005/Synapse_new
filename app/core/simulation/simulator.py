"""
Simulation Engine — generates candidate options from agent personalities and
user intent, then scores and ranks them.

This is the project's core differentiator: running simulation BEFORE negotiation
so the negotiation starts from the best possible position.
"""
import re
from app.schemas.agent_schema import PersonalityProfile
from app.schemas.negotiation_schema import SimulationOption, SimulationResult
from app.core.simulation.scoring import score_option


# ── Option Templates ──────────────────────────────────────────────────────────
# In Phase 2 these would be filled by Tavily / external API.
# For MVP, we generate synthetic options from the agent profiles.

FOOD_TYPES = ["veg", "non-veg", "vegan", "any"]
CUISINES = ["Indian", "Italian", "Chinese", "Mexican", "Continental", "Fast Food"]
PRICE_BANDS = [150, 200, 250, 300, 350, 400, 500, 600]


def _extract_budget_from_intent(intent: str, default: float = 500.0) -> float:
    """Parse budget hint from natural language, e.g. 'under 500' → 500."""
    match = re.search(r"(?:under|below|max|₹|rs\.?|inr)?\s*(\d+)", intent, re.IGNORECASE)
    if match:
        return float(match.group(1))
    return default


def _generate_candidate_options(
    profile_a: PersonalityProfile,
    profile_b: PersonalityProfile,
    intent: str,
    n: int = 8,
) -> list[dict]:
    """
    Synthesize n candidate options considering both personalities.
    In production, replace with Tavily API calls.
    """
    intent_budget = _extract_budget_from_intent(intent)
    shared_budget = min(profile_a.budget, profile_b.budget, intent_budget)

    options: list[dict] = []
    used: set[tuple] = set()

    # Prefer overlapping cuisines
    cuisines_a = profile_a.cuisine_pref or CUISINES
    cuisines_b = profile_b.cuisine_pref or CUISINES
    shared_cuisines = list(set(cuisines_a) & set(cuisines_b)) or CUISINES

    for i, cuisine in enumerate(CUISINES[:n]):
        # Determine food type: try to satisfy both
        if profile_a.food_pref == profile_b.food_pref:
            food_type = profile_a.food_pref
        elif "veg" in (profile_a.food_pref, profile_b.food_pref):
            food_type = "veg"  # safe middle ground
        else:
            food_type = "any"

        # Generate a cost around the shared budget
        cost_factor = 0.4 + (i % 6) * 0.12  # ranges from 0.40 to 1.00
        cost = round(shared_budget * cost_factor, 0)
        cost_a = round(cost * (0.5 + profile_a.flexibility * 0.1), 1)
        cost_b = round(cost - cost_a, 1)

        key = (cuisine, food_type, cost)
        if key in used:
            continue
        used.add(key)

        cuisine_choice = shared_cuisines[i % len(shared_cuisines)] if i < len(shared_cuisines) else cuisine

        options.append({
            "label": f"{cuisine_choice} Restaurant (₹{int(cost)})",
            "cost": cost,
            "cost_a": cost_a,
            "cost_b": cost_b,
            "food_type": food_type,
            "cuisine": cuisine_choice,
        })

    return options[:n]


# ── Public API ────────────────────────────────────────────────────────────────

class SimulationEngine:
    """
    Runs pre-negotiation simulation to rank candidate solutions.
    Step 3 of the AgentMesh negotiation flow.
    """

    @staticmethod
    def run(
        profile_a: PersonalityProfile,
        profile_b: PersonalityProfile,
        intent: str,
        n_options: int = 8,
    ) -> SimulationResult:
        raw_options = _generate_candidate_options(profile_a, profile_b, intent, n_options)
        scored: list[SimulationOption] = [
            score_option(profile_a, profile_b, opt, idx)
            for idx, opt in enumerate(raw_options)
        ]
        scored.sort(key=lambda o: o.score, reverse=True)
        best = scored[0]

        return SimulationResult(
            intent=intent,
            options=scored,
            best_option=best,
        )
