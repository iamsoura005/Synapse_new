from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "Predictive AgentMesh"
    debug: bool = False

    # Database
    database_url: str = "sqlite+aiosqlite:///./agentmesh.db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # AI Providers
    gemini_api_key: str = ""
    openai_api_key: str = ""

    # External APIs (optional)
    tavily_api_key: str = ""
    elevenlabs_api_key: str = ""

    # Telegram (optional)
    telegram_bot_token: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
