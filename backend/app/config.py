"""Application configuration using Pydantic Settings (Python 3.13+ compatible)."""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables or defaults."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_NAME: str = "DocumentPro"
    APP_VERSION: str = "2.4.0"
    ENVIRONMENT: str = "production"
    DEBUG: bool = False

    # Database: defaults to local SQLite for zero-friction startup; PostgreSQL in Docker/prod
    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'documentpro.db').as_posix()}"

    # Redis: optional, gracefully falls back to in-memory TTL cache if unavailable
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL_SECONDS: int = 86400

    # Security / JWT
    SECRET_KEY: str = "documentpro-enterprise-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    # File Upload
    MAX_FILE_SIZE_MB: int = 50
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")
    VECTOR_INDEX_DIR: str = str(BASE_DIR / "vector_store")
    ALLOWED_EXTENSIONS: list[str] = ["pdf", "txt", "md", "docx"]

    # LLM & Retrieval
    OPENAI_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o"
    EMBEDDING_MODEL: str = "facebook/dpr-ctx_encoder-single-nq-base"
    CHUNK_SIZE: int = 256
    CHUNK_OVERLAP: int = 64
    CONFIDENCE_THRESHOLD: float = 0.65
    MAX_SELF_CORRECTION_ITERATIONS: int = 3

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*",
    ]


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
