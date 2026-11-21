from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
from backend.app.core.config import settings
from backend.app.services.research import search_service, research_cache

router = APIRouter(prefix="/research", tags=["Research Infrastructure"])


class ResearchStatusResponse(BaseModel):
    search_provider: str
    is_mock: bool
    tavily_configured: bool
    max_results: int
    extraction_max_bytes: int
    extraction_timeout_seconds: int
    cache_stats: Dict[str, Any]
    status: str


@router.get("/status", response_model=ResearchStatusResponse)
async def get_research_status():
    """Returns research and web search infrastructure diagnostic readiness."""
    provider_name = search_service.provider.provider_name
    return ResearchStatusResponse(
        search_provider=provider_name,
        is_mock=(provider_name == "mock"),
        tavily_configured=bool(settings.TAVILY_API_KEY),
        max_results=settings.SEARCH_MAX_RESULTS,
        extraction_max_bytes=settings.EXTRACTION_MAX_BYTES,
        extraction_timeout_seconds=settings.EXTRACTION_TIMEOUT_SECONDS,
        cache_stats=research_cache.stats(),
        status="operational"
    )
