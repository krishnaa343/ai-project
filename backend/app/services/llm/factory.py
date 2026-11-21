from typing import Optional
from backend.app.core.config import settings
from backend.app.services.llm.base import BaseLLMProvider
from backend.app.services.llm.mock_provider import MockLLMProvider
from backend.app.services.llm.openai_provider import OpenAIProvider
from backend.app.services.llm.exceptions import LLMConfigurationError
from backend.app.core.logging import logger


class LLMFactory:
    """Instantiates the configured LLM provider according to environment settings."""

    @staticmethod
    def create_provider(provider_name: Optional[str] = None) -> BaseLLMProvider:
        name = (provider_name or settings.LLM_PROVIDER).lower().strip()
        logger.info(f"Initializing LLM provider: {name}")

        if name == "mock":
            return MockLLMProvider(model_name=settings.LLM_MODEL or "mock-deterministic")
        elif name == "openai":
            if not settings.OPENAI_API_KEY:
                logger.warning("OPENAI_API_KEY not configured. Falling back to MockLLMProvider.")
                return MockLLMProvider(model_name=settings.LLM_MODEL or "mock-fallback")
            return OpenAIProvider()
        else:
            logger.warning(f"Unknown LLM provider '{name}'. Falling back to MockLLMProvider.")
            return MockLLMProvider()
