import pytest
from backend.app.core.config import settings
from backend.app.services.llm.gemini_provider import GeminiProvider
from backend.app.services.llm.factory import LLMFactory
from backend.app.services.llm.exceptions import LLMConfigurationError, SearchError
from backend.app.services.research.search_providers import TavilySearchProvider
from backend.app.services.research.search_service import SearchService


def test_gemini_provider_missing_key_rejection():
    """Verify GeminiProvider explicitly rejects empty or missing API keys."""
    with pytest.raises(LLMConfigurationError) as exc_info:
        GeminiProvider(api_key="")
    assert "GEMINI_API_KEY must be provided" in str(exc_info.value)


def test_llm_factory_gemini_missing_key(monkeypatch):
    """Verify LLMFactory raises explicit error if gemini selected without API key."""
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    with pytest.raises(LLMConfigurationError) as exc_info:
        LLMFactory.create_provider("gemini")
    assert "GEMINI_API_KEY must be configured" in str(exc_info.value)


def test_llm_factory_openai_rejected():
    """Verify LLMFactory rejects OpenAI with clear deprecation notice."""
    with pytest.raises(LLMConfigurationError) as exc_info:
        LLMFactory.create_provider("openai")
    assert "OpenAI is no longer supported" in str(exc_info.value)


def test_tavily_provider_missing_key_rejection():
    """Verify TavilySearchProvider explicitly rejects missing API key."""
    with pytest.raises(SearchError) as exc_info:
        TavilySearchProvider(api_key="")
    assert "TAVILY_API_KEY must be configured" in str(exc_info.value)


def test_search_service_tavily_missing_key_rejection(monkeypatch):
    """Verify SearchService does not silently fall back to mock if Tavily key is missing."""
    monkeypatch.setattr(settings, "SEARCH_PROVIDER", "tavily")
    monkeypatch.setattr(settings, "TAVILY_API_KEY", "")
    with pytest.raises(SearchError) as exc_info:
        SearchService()
    assert "TAVILY_API_KEY must be configured" in str(exc_info.value)
