from pydantic import BaseModel, Field
from typing import Any, Optional
from enum import Enum


class NegotiationStatusEnum(str, Enum):
    IDLE = "idle"
    SIMULATING = "simulating"
    NEGOTIATING = "negotiating"
    AGREED = "agreed"
    FAILED = "failed"


# ── Simulation ────────────────────────────────────────────────────────────────

class SimulationRequest(BaseModel):
    agent_a_id: int
    agent_b_id: int
    intent: str = Field(..., description="Natural language intent, e.g. 'Plan dinner under 500'")
    context: dict[str, Any] = Field(default_factory=dict, description="Optional extra context")


class SimulationOption(BaseModel):
    option_id: int
    label: str
    details: dict[str, Any]
    score: float = Field(..., ge=0.0, le=1.0)
    satisfaction_a: float
    satisfaction_b: float
    conflict_penalty: float


class SimulationResult(BaseModel):
    intent: str
    options: list[SimulationOption]
    best_option: SimulationOption


# ── Negotiation ───────────────────────────────────────────────────────────────

class NegotiationCreate(BaseModel):
    agent_a_id: int
    agent_b_id: int
    intent: str


class OfferSchema(BaseModel):
    label: str
    cost_split: list[float] = Field(..., min_length=2, max_length=2)
    concession: float = Field(default=0.0, ge=0.0, le=1.0)
    satisfaction: float = Field(default=0.5, ge=0.0, le=1.0)
    details: dict[str, Any] = Field(default_factory=dict)


class NegotiationRoundSchema(BaseModel):
    round_no: int
    agent_id: int
    offer: OfferSchema


class NegotiationRead(BaseModel):
    id: int
    agent_a_id: int
    agent_b_id: int
    intent: Optional[str]
    status: NegotiationStatusEnum
    rounds: list[NegotiationRoundSchema] = []
    result: Optional[dict[str, Any]] = None
    proof_hash: Optional[str] = None

    model_config = {"from_attributes": True}


class FinalDecision(BaseModel):
    negotiation_id: int
    decision: str
    split: list[float]
    confidence: float
    proof_hash: Optional[str] = None
    summary: Optional[str] = None
