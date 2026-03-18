"""Common helper utilities shared across the codebase."""
import re
import json
from typing import Any


def safe_parse_json(raw: str) -> dict | None:
    """Extract and parse first JSON object from an LLM response string."""
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group())
    except json.JSONDecodeError:
        return None


def clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    """Clamp a float to [lo, hi]."""
    return max(lo, min(hi, value))


def extract_budget(text: str, default: float = 500.0) -> float:
    """Pull a numeric budget from free text."""
    match = re.search(r"(?:under|below|max|₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)", text, re.IGNORECASE)
    return float(match.group(1)) if match else default


def sanitise_offer(offer: dict[str, Any]) -> dict[str, Any]:
    """Ensure offer dict has required fields with safe defaults."""
    return {
        "label": offer.get("label", "Unknown"),
        "cost_split": offer.get("cost_split", [0.0, 0.0]),
        "concession": clamp(offer.get("concession", 0.0)),
        "satisfaction": clamp(offer.get("satisfaction", 0.5)),
        "details": offer.get("details", {}),
    }
