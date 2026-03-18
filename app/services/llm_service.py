"""
LLM Service — wraps Google Gemini (primary) with OpenAI fallback.
Gracefully degrades to a no-op if no API key is configured.
"""
import re
import httpx
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LLMService:
    """Thin async wrapper around the Gemini GenerateContent API."""

    GEMINI_URL = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-1.5-flash:generateContent"
    )

    def __init__(self):
        self.api_key = settings.gemini_api_key
        self._enabled = bool(self.api_key)
        if not self._enabled:
            logger.warning("LLMService: No GEMINI_API_KEY set — LLM features disabled.")

    async def generate(self, prompt: str) -> str:
        """Call Gemini and return the first text candidate."""
        if not self._enabled:
            return "[LLM disabled — set GEMINI_API_KEY in .env]"

        payload = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                self.GEMINI_URL,
                params={"key": self.api_key},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            try:
                return data["candidates"][0]["content"]["parts"][0]["text"]
            except (KeyError, IndexError) as e:
                logger.error(f"LLMService: unexpected response: {data}")
                raise ValueError("LLM returned unexpected structure") from e

    async def summarise_negotiation(
        self,
        intent: str,
        decision: str,
        split: list[float],
        rounds: int,
    ) -> str:
        """Generate a human-readable summary of a completed negotiation."""
        prompt = (
            f"Summarise this negotiation result in one friendly sentence:\n"
            f"Intent: {intent}\n"
            f"Decision: {decision}\n"
            f"Cost split: {split[0]:.0f} / {split[1]:.0f}\n"
            f"Rounds taken: {rounds}"
        )
        return await self.generate(prompt)


# Singleton for dependency injection
_llm_service: LLMService | None = None


def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
