"""Application configuration via environment variables."""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    # ── Ollama (local — fastest, no rate limits) ───────────────
    ollama_model: str = Field("qwen2.5:7b", env="OLLAMA_MODEL")
    ollama_base_url: str = Field("http://localhost:11434", env="OLLAMA_BASE_URL")

    # ── Gemini (cloud fallback) ────────────────────────────────
    google_api_key: str = Field("", env="GOOGLE_API_KEY")
    gemini_model: str = Field("gemini-2.5-flash", env="GEMINI_MODEL")

    # ── OpenAI (cloud fallback) ────────────────────────────────
    openai_api_key: str = Field("", env="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4o-mini", env="OPENAI_MODEL")

    @property
    def llm_provider(self) -> str:
        """
        Provider priority:
          1. ollama  — if USE_OLLAMA=true or no cloud keys set
          2. gemini  — if GOOGLE_API_KEY is set
          3. openai  — if OPENAI_API_KEY is set
        """
        if self.use_ollama:
            return "ollama"
        if self.google_api_key and not self.google_api_key.startswith("placeholder"):
            return "gemini"
        if self.openai_api_key and not self.openai_api_key.startswith("sk-placeholder"):
            return "openai"
        return "ollama"  # default to local

    use_ollama: bool = Field(True, env="USE_OLLAMA")

    app_env: str = Field("development", env="APP_ENV")
    log_level: str = Field("INFO", env="LOG_LEVEL")

    cors_origins: str = Field(
        "http://localhost:5173,http://localhost:3000", env="CORS_ORIGINS"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
