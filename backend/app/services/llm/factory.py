from typing import Optional
from backend.app.core.config import settings
from backend.app.services.llm.base import BaseLLMProvider
from backend.app.services.llm.mock_provider import MockLLMProvider
from backend.app.services.llm.gemini_provider import GeminiProvider
from backend.app.services.llm.exceptions import LLMConfigurationError
from backend.app.core.logging import logger


class LLMFactory:
    """
    Centralized LLM factory for NEXUS.
    Exclusively provisions Google Gemini API as the primary AI inference provider,
    and MockLLMProvider for explicitly configured test/development environments.
    """

    @staticmethod
    def create_provider(provider_name: Optional[str] = None) -> BaseLLMProvider:
        name = (provider_name or settings.LLM_PROVIDER).lower().strip()
        logger.info(f"Initializing LLM provider: {name}")

        if name == "gemini":
            if not settings.GEMINI_API_KEY:
                raise LLMConfigurationError(
                    "GEMINI_API_KEY must be configured when LLM_PROVIDER is 'gemini'. "
                    "Silent fallback to mock is strictly disabled."
                )
            return GeminiProvider()
        elif name == "mock":
            return MockLLMProvider(model_name=settings.LLM_MODEL or "mock-deterministic")
        elif name == "openai":
            raise LLMConfigurationError(
                "OpenAI is no longer supported in NEXUS. Please configure LLM_PROVIDER='gemini' "
                "with a valid GEMINI_API_KEY."
            )
        else:
            raise LLMConfigurationError(
                f"Unsupported LLM provider '{name}'. Only 'gemini' (live) and 'mock' "
                "(development/testing) are supported."
            )
