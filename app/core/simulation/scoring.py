"""
Scoring functions for the simulation engine.

Core formula:
    score = (satisfaction_a + satisfaction_b) / 2 - conflict_penalty

Satisfaction is computed from:
  - Budget match ratio
  - Food preference alignment
  - Cuisine overlap
"""
from app.schemas.agent_schema import PersonalityProfile
from app.schemas.negotiation_schema import SimulationOption


# ── Satisfaction helpers ──────────────────────────────────────────────────────

def _budget_satisfaction(agent_budget: float, option_cost: float) -> float:
    """Returns how comfortable the agent is with the option cost (0–1)."""
    if option_cost <= 0:
        return 1.0
    if option_cost > agent_budget:
        # Over budget — penalty scales with overshoot
        overshoot = (option_cost - agent_budget) / agent_budget
        return max(0.0, 1.0 - overshoot)
    # Under budget — satisfaction scales with headroom
    return min(1.0, (agent_budget - option_cost) / agent_budget * 0.4 + 0.6)


def _food_pref_satisfaction(agent_pref: str, option_food_type: str) -> float:
    """Simple food preference match score."""
    if agent_pref == "any" or option_food_type == "any":
        return 0.8
    if agent_pref == option_food_type:
        return 1.0
    # Partial matches
    compatible = {
        ("veg", "vegan"): 0.7,
        ("vegan", "veg"): 0.4,
        ("non-veg", "veg"): 0.5,
        ("veg", "non-veg"): 0.3,
    }
    return compatible.get((agent_pref, option_food_type), 0.2)


def _cuisine_overlap(agent_cuisines: list[str], option_cuisine: str) -> float:
    if not agent_cuisines:
        return 0.8
    if option_cuisine in agent_cuisines:
        return 1.0
    return 0.4


def _conflict_penalty(sat_a: float, sat_b: float) -> float:
    """High penalty when one agent is very unhappy — models real friction."""
    gap = abs(sat_a - sat_b)
    low = min(sat_a, sat_b)
    return gap * 0.3 + (1.0 - low) * 0.1


# ── Main scoring function ─────────────────────────────────────────────────────

def score_option(
    profile_a: PersonalityProfile,
    profile_b: PersonalityProfile,
    option: dict,
    option_id: int,
) -> SimulationOption:
    """
    Score a single candidate option against two agent personality profiles.
    `option` dict expected keys: label, cost (per agent as [a, b]), food_type, cuisine.
    """
    cost_a = option.get("cost_a", option.get("cost", 0) / 2)
    cost_b = option.get("cost_b", option.get("cost", 0) / 2)
    food_type = option.get("food_type", "any")
    cuisine = option.get("cuisine", "")

    # Agent A satisfaction
    bud_a = _budget_satisfaction(profile_a.budget, cost_a)
    food_a = _food_pref_satisfaction(profile_a.food_pref, food_type)
    cuis_a = _cuisine_overlap(profile_a.cuisine_pref, cuisine)
    sat_a = (bud_a * 0.5 + food_a * 0.35 + cuis_a * 0.15)

    # Agent B satisfaction
    bud_b = _budget_satisfaction(profile_b.budget, cost_b)
    food_b = _food_pref_satisfaction(profile_b.food_pref, food_type)
    cuis_b = _cuisine_overlap(profile_b.cuisine_pref, cuisine)
    sat_b = (bud_b * 0.5 + food_b * 0.35 + cuis_b * 0.15)

    penalty = _conflict_penalty(sat_a, sat_b)
    final_score = (sat_a + sat_b) / 2 - penalty

    return SimulationOption(
        option_id=option_id,
        label=option.get("label", f"Option {option_id}"),
        details=option,
        score=round(max(0.0, min(1.0, final_score)), 4),
        satisfaction_a=round(sat_a, 4),
        satisfaction_b=round(sat_b, 4),
        conflict_penalty=round(penalty, 4),
    )
