from pydantic_settings import BaseSettings, SettingsConfigDict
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

    # LLM Infrastructure (Google Gemini Exclusive Provider)
    LLM_PROVIDER: str = "gemini"  # "gemini" | "mock"
    LLM_MODEL: str = "gemini-flash-lite-latest"
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None  # Deprecated / unused
    LLM_TEMPERATURE: float = 0.2
    LLM_MAX_OUTPUT_TOKENS: int = 2000
    LLM_TIMEOUT_SECONDS: int = 60

    # Web Search Infrastructure (Tavily Exclusive Provider)
    SEARCH_PROVIDER: str = "tavily"  # "tavily" | "mock"
    TAVILY_API_KEY: Optional[str] = None
    SEARCH_MAX_RESULTS: int = 5
    SEARCH_TIMEOUT_SECONDS: int = 15

    # Web Content Extraction & SSRF Protections
    EXTRACTION_MAX_BYTES: int = 1_048_576  # 1 MB maximum download size
    EXTRACTION_TIMEOUT_SECONDS: int = 15

    # Research Caching
    CACHE_DEFAULT_TTL_SECONDS: int = 3600  # 1 hour
    CACHE_MAX_ENTRIES: int = 1000

    # Qdrant Vector DB
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None

    # Security
    SECRET_KEY: str = "nexus_default_development_secret_key_needs_override_in_production"

    # API Cost & Resource Safeguards
    MAX_LLM_CALLS_PER_INVESTIGATION: int = 50
    MAX_TOKENS_PER_INVESTIGATION: int = 200_000


settings = Settings()
