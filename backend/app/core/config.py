from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """
    Centralized configuration management for NEXUS.
    Loads from environment variables and .env file.
    Does not crash when optional keys or external services are absent.
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Application
    APP_NAME: str = "NEXUS"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_VERSION: str = "1.0.0"

    # Server
    BACKEND_HOST: str = "127.0.0.1"
    BACKEND_PORT: int = 8000

    # Frontend / CORS
    FRONTEND_URL: str = "http://localhost:5173"

    # Database (PostgreSQL - SQLAlchemy 2.x)
    DATABASE_URL: Optional[str] = None
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_POOL_TIMEOUT: int = 30

    # LLM Settings (Mock provider by default for zero-cost Phase 1 & 2)
    LLM_PROVIDER: str = "mock"
    LLM_MODEL: str = "gpt-4o-mini"
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None

    # Search & External APIs
    TAVILY_API_KEY: Optional[str] = None

    # Qdrant Vector DB
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None

    # Security
    SECRET_KEY: str = "nexus_default_development_secret_key_needs_override_in_production"

    # API Cost & Resource Safeguards
    MAX_LLM_CALLS_PER_INVESTIGATION: int = 50
    MAX_TOKENS_PER_INVESTIGATION: int = 200_000


settings = Settings()
