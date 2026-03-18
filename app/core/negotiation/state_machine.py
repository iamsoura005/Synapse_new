"""
Turn-based negotiation state machine.

States:
    IDLE → SIMULATING → NEGOTIATING → AGREED | FAILED

Transitions are driven by the NegotiationEngine.
"""
from enum import Enum


class NegotiationState(str, Enum):
    IDLE = "idle"
    SIMULATING = "simulating"
    NEGOTIATING = "negotiating"
    AGREED = "agreed"
    FAILED = "failed"


# Valid state transitions
_TRANSITIONS: dict[NegotiationState, list[NegotiationState]] = {
    NegotiationState.IDLE: [NegotiationState.SIMULATING],
    NegotiationState.SIMULATING: [NegotiationState.NEGOTIATING, NegotiationState.FAILED],
    NegotiationState.NEGOTIATING: [NegotiationState.AGREED, NegotiationState.FAILED, NegotiationState.NEGOTIATING],
    NegotiationState.AGREED: [],
    NegotiationState.FAILED: [],
}


class StateMachine:
    def __init__(self, initial: NegotiationState = NegotiationState.IDLE):
        self.state = initial

    def can_transition(self, target: NegotiationState) -> bool:
        return target in _TRANSITIONS.get(self.state, [])

    def transition(self, target: NegotiationState) -> NegotiationState:
        if not self.can_transition(target):
            raise ValueError(
                f"Invalid transition: {self.state} → {target}. "
                f"Allowed: {_TRANSITIONS.get(self.state, [])}"
            )
        self.state = target
        return self.state

    def is_terminal(self) -> bool:
        return self.state in (NegotiationState.AGREED, NegotiationState.FAILED)
