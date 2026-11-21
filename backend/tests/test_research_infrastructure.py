import pytest
from backend.app.services.research.search_providers import MockSearchProvider
from backend.app.services.research.search_service import SearchService
from backend.app.services.research.research_cache import ResearchCache
from backend.app.services.research.research_utils import extract_domain, normalize_url, deduplicate_urls
from backend.app.services.research.extraction_service import WebExtractionService
from backend.app.services.llm.exceptions import SSRFSecurityError, SearchError


def test_research_utils():
    domain = extract_domain("https://www.example.com/reports/2026?query=test#section")
    assert domain == "example.com"

    normalized = normalize_url("https://example.com/path//?a=1#frag")
    assert normalized == "https://example.com/path?a=1"

    deduped = deduplicate_urls([
        "https://example.com/path/",
        "https://example.com/path",
        "https://other.com/"
    ])
    assert len(deduped) == 2


@pytest.mark.asyncio
async def test_mock_search_service():
    provider = MockSearchProvider()
    service = SearchService(provider=provider)
    res = await service.search(query="B2B cloud cost optimizer", max_results=3)

    assert res.provider == "mock"
    assert len(res.results) == 3
    assert res.results[0].domain != ""
    assert res.results[0].url.startswith("https://")


@pytest.mark.asyncio
async def test_multi_search_deduplication():
    provider = MockSearchProvider()
    service = SearchService(provider=provider)
    aggregated = await service.multi_search(
        queries=["cloud optimization", "cloud optimization"],
        max_results_per_query=3
    )
    # Deduplication across repetitive queries
    urls = [item.url for item in aggregated]
    assert len(urls) == len(set(urls))


def test_research_cache_hit_miss_and_invalidation():
    cache = ResearchCache(default_ttl_seconds=10, max_entries=5)
    cache.set("key1", "sample_data")
    assert cache.get("key1") == "sample_data"
    assert cache.stats()["hits"] == 1

    assert cache.get("missing_key") is None
    assert cache.stats()["misses"] == 1

    cache.invalidate("key1")
    assert cache.get("key1") is None


def test_ssrf_security_protections():
    extractor = WebExtractionService()

    # Rejection of localhost
    with pytest.raises(SSRFSecurityError):
        extractor.validate_destination_safety("http://localhost:8000/internal")

    # Rejection of 127.0.0.1 loopback
    with pytest.raises(SSRFSecurityError):
        extractor.validate_destination_safety("http://127.0.0.1:5432")

    # Rejection of private IP ranges
    with pytest.raises(SSRFSecurityError):
        extractor.validate_destination_safety("http://192.168.1.1/admin")

    with pytest.raises(SSRFSecurityError):
        extractor.validate_destination_safety("http://10.0.0.1/metadata")

    # Rejection of unsafe protocols
    with pytest.raises(SSRFSecurityError):
        extractor.validate_destination_safety("file:///etc/passwd")

    with pytest.raises(SSRFSecurityError):
        extractor.validate_destination_safety("ftp://example.com/resource")
