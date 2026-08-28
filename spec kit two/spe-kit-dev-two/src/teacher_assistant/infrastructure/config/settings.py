"""Settings configuration for the Teacher Assistant."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Loads and validates all runtime configuration from environment variables or .env."""

    openai_api_key: str
    openai_model: str = "gpt-4o"
    openai_temperature: float = 0.7
    openai_max_tokens: int = 1000
    langsmith_api_key: str | None = None
    langsmith_project: str = "teacher-assistant-phase-1"
    log_level: str = "INFO"
    chromadb_path: str = "data/chromadb"
    default_collection: str = "teacher-assistant"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_device: str = "cpu"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
