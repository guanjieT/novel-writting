from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List


@dataclass
class Settings:
    app_env: str = os.getenv("APP_ENV", "dev")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5")
    use_openai_by_default: bool = os.getenv("NOVEL_AGENT_USE_OPENAI", "0") == "1"
    vector_store_ids: List[str] = field(default_factory=lambda: [item.strip() for item in os.getenv("OPENAI_VECTOR_STORE_IDS", "").split(",") if item.strip()])
    hosted_search_model: str = os.getenv("OPENAI_HOSTED_SEARCH_MODEL", "gpt-4.1")
    web_host: str = os.getenv("NOVEL_AGENT_WEB_HOST", "127.0.0.1")
    web_port: int = int(os.getenv("NOVEL_AGENT_WEB_PORT", "8000"))

    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key)


def get_settings() -> Settings:
    return Settings()
