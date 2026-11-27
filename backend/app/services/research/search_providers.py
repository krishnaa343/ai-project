from abc import ABC, abstractmethod
from typing import List, Optional
import httpx

from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.services.research.research_models import SearchResponse, SearchResultItem
from backend.app.services.research.research_utils import extract_domain, normalize_query, deduplicate_urls
from backend.app.services.llm.exceptions import SearchError


class BaseSearchProvider(ABC):
    """Abstract interface for all web search providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        pass

    @abstractmethod
    async def search(self, query: str, max_results: int = 5) -> SearchResponse:
        pass


class MockSearchProvider(BaseSearchProvider):
    """
    Deterministic Mock Web Search Provider.
    Returns structured results clearly labeled as simulation, without calling external search engines.
    """

    def __init__(self, simulate_failure: bool = False):
        self.simulate_failure = simulate_failure

    @property
    def provider_name(self) -> str:
        return "mock"

    async def search(self, query: str, max_results: int = 5) -> SearchResponse:
        if self.simulate_failure:
            raise SearchError("Simulated search engine failure")

        norm_q = normalize_query(query)
        logger.info(f"[MockSearch] Searching for: '{norm_q}' (limit={max_results})")

        # Synthesize realistic structured mock search items
        results = [
            SearchResultItem(
                title=f"Market Intelligence Overview: {query.title()}",
                url=f"https://industry-benchmarks.org/reports/{abs(hash(query)) % 10000}",
                snippet=f"Comprehensive industry trends and market growth data analyzing {query}.",
                domain="industry-benchmarks.org",
                query=query
            ),
            SearchResultItem(
                title=f"Economic Sizing and Demand Dynamics for {query.title()}",
                url=f"https://global-trade-analysis.com/research/{abs(hash(query) + 1) % 10000}",
                snippet=f"Statistical analysis and demographic purchasing demand estimates related to {query}.",
                domain="global-trade-analysis.com",
                query=query
            ),
            SearchResultItem(
                title=f"Competitive Landscape & Venture Feasibility: {query.title()}",
                url=f"https://startup-feasibility.io/market/{abs(hash(query) + 2) % 10000}",
                snippet=f"Operational parameters, unit economics, and competitive barriers in {query}.",
                domain="startup-feasibility.io",
                query=query
            ),
        ]

        limited = results[:max_results]
        return SearchResponse(
            query=query,
            results=limited,
            total_results=len(limited),
            provider="mock",
            cached=False
        )


class TavilySearchProvider(BaseSearchProvider):
    """
    Tavily Web Search Provider implementation.
    Optional and active only when TAVILY_API_KEY is configured.
    """

    def __init__(self, api_key: Optional[str] = None):
        if api_key is not None:
            self.api_key = api_key
        else:
            self.api_key = settings.TAVILY_API_KEY
        if not self.api_key:
            raise SearchError("TAVILY_API_KEY must be configured to use TavilySearchProvider")
        self.endpoint = "https://api.tavily.com/search"

    @property
    def provider_name(self) -> str:
        return "tavily"

    async def search(self, query: str, max_results: int = 5) -> SearchResponse:
        headers = {"Content-Type": "application/json"}
        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": max_results,
            "include_domains": [],
            "exclude_domains": []
        }

        try:
            async with httpx.AsyncClient(timeout=settings.SEARCH_TIMEOUT_SECONDS) as client:
                res = await client.post(self.endpoint, json=payload, headers=headers)
                if res.status_code != 200:
                    raise SearchError(f"Tavily search API returned HTTP {res.status_code}: {res.text}")
                
                data = res.json()
                results_raw = data.get("results", [])

                items: List[SearchResultItem] = []
                for r in results_raw:
                    u = r.get("url", "")
                    items.append(
                        SearchResultItem(
                            title=r.get("title", "Untitled Source"),
                            url=u,
                            snippet=r.get("content", ""),
                            domain=extract_domain(u),
                            query=query
                        )
                    )

                return SearchResponse(
                    query=query,
                    results=items,
                    total_results=len(items),
                    provider="tavily",
                    cached=False
                )
        except httpx.TimeoutException:
            raise SearchError(f"Tavily search request timed out after {settings.SEARCH_TIMEOUT_SECONDS}s")
        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            raise SearchError(f"Tavily error: {str(e)}")
