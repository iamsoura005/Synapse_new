"""SHA-256 hashing utilities for negotiation outcome proof layer."""
import hashlib
import json
from datetime import datetime


def hash_decision(decision_dict: dict) -> str:
    """
    Produce a deterministic SHA-256 hash of a negotiation decision.
    The hash can be stored on-chain in Phase 2 as tamper-proof proof.
    """
    canonical = json.dumps(
        {**decision_dict, "_ts": datetime.utcnow().isoformat()[:19]},
        sort_keys=True,
        ensure_ascii=True,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def hash_string(value: str) -> str:
    """Generic SHA-256 of a plain string."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()
