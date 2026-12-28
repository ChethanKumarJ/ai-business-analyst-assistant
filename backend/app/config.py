import os
from functools import lru_cache

class Settings:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.demo_mode_env = os.getenv("DEMO_MODE", "").lower() in ("1", "true", "yes")
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./ai_ba_assistant.db")
        self.cors_origins = [o.strip() for o in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
        self.max_upload_mb = int(os.getenv("MAX_UPLOAD_MB", "10"))

    @property
    def demo_mode(self) -> bool:
        return self.demo_mode_env or not self.openai_api_key

@lru_cache
def get_settings() -> Settings:
    return Settings()
