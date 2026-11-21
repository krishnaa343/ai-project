from typing import List, Optional
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.services.research.search_providers import BaseSearchProvider, MockSearchProvider, TavilySearchProvider
from backend.app.services.research.research_models import SearchResponse, SearchResultItem
from backend.app.services.research.research_cache import research_cache
from backend.app.services.research.research_utils import normalize_query


class SearchService:
    """
    Centralized Search Service facade used by all specialist agents.
    Provides multi-query aggregation, caching, deduplication, and provider abstraction.
    """

    def __init__(self, provider: Optional[BaseSearchProvider] = None):
        if provider:
            self._provider = provider
        elif settings.SEARCH_PROVIDER == "tavily" and settings.TAVILY_API_KEY:
            self._provider = TavilySearchProvider()
        else:
            self._provider = MockSearchProvider()

    @property
    def provider(self) -> BaseSearchProvider:
        return self._provider

    def set_provider(self, provider: BaseSearchProvider):
        self._provider = provider

    async def search(
        self,
        query: str,
        max_results: Optional[int] = None,
        bypass_cache: bool = False
    ) -> SearchResponse:
        """Search a single query with caching."""
        norm_q = normalize_query(query)
        cache_key = f"search:{self._provider.provider_name}:{norm_q}"

        if not bypass_cache:
            cached_val: Optional[SearchResponse] = research_cache.get(cache_key)
            if cached_val is not None:
                cached_val.cached = True
                return cached_val

        limit = max_results or settings.SEARCH_MAX_RESULTS
        response = await self._provider.search(query=norm_q, max_results=limit)

        # Store in cache
        research_cache.set(cache_key, response)
        return response

    async def multi_search(
        self,
        queries: List[str],
        max_results_per_query: int = 3,
        bypass_cache: bool = False
    ) -> List[SearchResultItem]:
        """
        Execute multiple search queries in batch, deduplicating URLs across the aggregated result list.
        """
        seen_urls = set()
        aggregated: List[SearchResultItem] = []

        for q in queries:
            try:
                res = await self.search(q, max_results=max_results_per_query, bypass_cache=bypass_cache)
                for item in res.results:
                    if item.url not in seen_urls:
                        seen_urls.add(item.url)
                        aggregated.append(item)
            except Exception as e:
                logger.warning(f"Failed query '{q}' in multi_search: {e}")

        return aggregated


search_service = SearchService()
