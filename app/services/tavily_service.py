"""
Tavily Service — fetches real-world restaurant/vendor data.
Falls back to empty list if no API key is configured.
"""
import httpx
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class TavilyService:
    API_URL = "https://api.tavily.com/search"

    def __init__(self):
        self.api_key = settings.tavily_api_key
        self._enabled = bool(self.api_key)
        if not self._enabled:
            logger.warning("TavilyService: No TAVILY_API_KEY set — using stub data.")

    async def search(self, query: str, max_results: int = 5) -> list[dict]:
        """Search Tavily for real options matching the query."""
        if not self._enabled:
            return []  # Simulator will use synthetic options instead

        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": max_results,
            "include_answer": False,
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(self.API_URL, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data.get("results", [])
