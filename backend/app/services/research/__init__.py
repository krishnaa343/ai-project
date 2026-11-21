from backend.app.services.research.search_service import SearchService, search_service
from backend.app.services.research.search_providers import BaseSearchProvider, MockSearchProvider, TavilySearchProvider
from backend.app.services.research.extraction_service import WebExtractionService, extraction_service
from backend.app.services.research.evidence_manager import EvidenceManager, evidence_manager
from backend.app.services.research.research_cache import ResearchCache, research_cache
from backend.app.services.research.research_models import (
    SearchResultItem,
    SearchResponse,
    ExtractedWebpage,
    EvidenceItem,
    EvidenceType,
)
from backend.app.services.research.research_utils import (
    extract_domain,
    normalize_query,
    normalize_url,
    deduplicate_urls,
)

__all__ = [
    "SearchService",
    "search_service",
    "BaseSearchProvider",
    "MockSearchProvider",
    "TavilySearchProvider",
    "WebExtractionService",
    "extraction_service",
    "EvidenceManager",
    "evidence_manager",
    "ResearchCache",
    "research_cache",
    "SearchResultItem",
    "SearchResponse",
    "ExtractedWebpage",
    "EvidenceItem",
    "EvidenceType",
    "extract_domain",
    "normalize_query",
    "normalize_url",
    "deduplicate_urls",
]
