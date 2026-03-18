"""
Negotiation strategies — chosen based on agent flexibility score.

Strategies determine:
  - How much the agent concedes per round
  - How they split costs
  - How quickly they accept an offer
"""
from dataclasses import dataclass
from app.schemas.agent_schema import PersonalityProfile
from app.schemas.negotiation_schema import OfferSchema, SimulationOption


@dataclass
class StrategyConfig:
    name: str
    concession_rate: float      # How much concession per round (0-1)
    acceptance_threshold: float # Minimum satisfaction to accept offer
    cost_bias: float            # 0.5 = equal split, <0.5 = wants less, >0.5 = offers more


def _pick_strategy(flexibility: float) -> StrategyConfig:
    if flexibility >= 0.7:
        return StrategyConfig(
            name="Collaborative",
            concession_rate=0.20,
            acceptance_threshold=0.45,
            cost_bias=0.5,
        )
    elif flexibility >= 0.4:
        return StrategyConfig(
            name="Accommodating",
            concession_rate=0.12,
            acceptance_threshold=0.55,
            cost_bias=0.52,
        )
    else:
        return StrategyConfig(
            name="Competitive",
            concession_rate=0.06,
            acceptance_threshold=0.65,
            cost_bias=0.45,
        )


class NegotiationStrategy:
    """
    Generates an offer for an agent given the current round and last offer seen.
    """

    def __init__(self, profile: PersonalityProfile):
        self.profile = profile
        self.config = _pick_strategy(profile.flexibility)

    def make_offer(
        self,
        best_option: SimulationOption,
        round_no: int,
        last_offer: OfferSchema | None,
    ) -> OfferSchema:
        if last_offer is None:
            # First offer — start from best simulated option
            cost_total = best_option.details.get("cost", 400)
            my_share = round(cost_total * self.config.cost_bias, 2)
            other_share = round(cost_total - my_share, 2)
            return OfferSchema(
                label=best_option.label,
                cost_split=[my_share, other_share],
                concession=0.0,
                satisfaction=best_option.satisfaction_a,
                details=best_option.details,
            )

        # Counter-offer: concede a bit each round
        concession = min(
            1.0, (round_no * self.config.concession_rate)
        )
        cost_total = sum(last_offer.cost_split)
        my_share = round(cost_total * (self.config.cost_bias + concession * 0.05), 2)
        other_share = round(cost_total - my_share, 2)

        new_satisfaction = min(
            1.0, last_offer.satisfaction + concession * 0.1
        )

        return OfferSchema(
            label=last_offer.label,
            cost_split=[my_share, other_share],
            concession=round(concession, 3),
            satisfaction=round(new_satisfaction, 3),
            details=last_offer.details,
        )

    def should_accept(self, offer: OfferSchema) -> bool:
        """Decide whether to accept an incoming offer."""
        return offer.satisfaction >= self.config.acceptance_threshold
