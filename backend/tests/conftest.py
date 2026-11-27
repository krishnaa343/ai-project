import pytest
from backend.app.core.config import settings


@pytest.fixture(autouse=True)
def force_test_mock_providers(monkeypatch):
    """
    Ensures automated unit and integration tests run deterministically.
    Forces mock LLM and mock search providers regardless of .env contents.
    Also patches the module-level search_service singleton's internal provider
    so tests that run after import still get the mock (not live Tavily).
    """
    monkeypatch.setattr(settings, "LLM_PROVIDER", "mock")
    monkeypatch.setattr(settings, "SEARCH_PROVIDER", "mock")

    from backend.app.services.research import search_service
    from backend.app.services.research.search_providers import MockSearchProvider
    original_provider = getattr(search_service, "_provider", None)
    search_service._provider = MockSearchProvider()

    yield

    if original_provider is not None:
        search_service._provider = original_provider
