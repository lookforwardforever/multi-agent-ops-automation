from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


class Settings:
    """Application settings loaded from environment variables."""

    app_name: str = os.getenv("APP_NAME", "Multi Agent Ops Automation")
    database_path: str = os.getenv("OPS_DATABASE_PATH", "./data/ops.db")
    dry_run: bool = os.getenv("OPS_DRY_RUN", "true").lower() in {"1", "true", "yes", "on"}
    use_llm: bool = os.getenv("OPS_USE_LLM", "false").lower() in {"1", "true", "yes", "on"}
    llm_model: str = os.getenv("OPS_LLM_MODEL", "gpt-4o-mini")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    webhook_url: str = os.getenv("OPS_WEBHOOK_URL", "")

    def ensure_data_dir(self) -> None:
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)


settings = Settings()
