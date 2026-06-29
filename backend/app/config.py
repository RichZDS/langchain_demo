import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = "AI 全文生成 API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    ai_mode: str = os.getenv("AI_MODE", "demo")
    ai_api_key: str = os.getenv("AI_API_KEY", "")
    ai_base_url: str = os.getenv("AI_BASE_URL", "https://api.openai.com/v1")
    ai_model: str = os.getenv("AI_MODEL", "gpt-4.1-mini")
    cors_origins: tuple[str, ...] = (
        "http://localhost:9000",
        "http://127.0.0.1:9000",
    )


settings = Settings()
