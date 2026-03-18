from pydantic import BaseModel, Field
from typing import Optional


class PersonalityProfile(BaseModel):
    """Describes an agent's behavioral profile used during negotiation/simulation."""
    budget: float = Field(default=500.0, ge=0, description="Maximum spending budget")
    food_pref: str = Field(default="any", description="Food preference: veg, non-veg, vegan, any")
    flexibility: float = Field(default=0.5, ge=0.0, le=1.0, description="Willingness to compromise (0=rigid, 1=very flexible)")
    time_sensitivity: float = Field(default=0.5, ge=0.0, le=1.0, description="How time-critical decisions are")
    location_pref: str = Field(default="any", description="Preferred area/location")
    cuisine_pref: list[str] = Field(default_factory=list, description="Preferred cuisine types")
    extra: dict = Field(default_factory=dict, description="Domain-specific extra preferences")


class AgentCreate(BaseModel):
    """Input schema for creating a new user + agent."""
    name: str = Field(..., min_length=1, max_length=128)
    telegram_id: Optional[str] = None
    personality: PersonalityProfile = Field(default_factory=PersonalityProfile)


class AgentRead(BaseModel):
    """Output schema for an agent."""
    id: int
    user_id: int
    personality: PersonalityProfile

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_agent(cls, agent) -> "AgentRead":
        return cls(
            id=agent.id,
            user_id=agent.user_id,
            personality=PersonalityProfile(**agent.personality_json),
        )


class AgentPersonalityUpdate(BaseModel):
    personality: PersonalityProfile
