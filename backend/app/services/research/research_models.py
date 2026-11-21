from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl


class EvidenceType(str, Enum):
    SEARCH_SNIPPET = "SEARCH_SNIPPET"
    EXTRACTED_WEBPAGE = "EXTRACTED_WEBPAGE"
    INDUSTRY_BENCHMARK = "INDUSTRY_BENCHMARK"
    REGULATORY_FILING = "REGULATORY_FILING"
    AI_INTERPRETATION = "AI_INTERPRETATION"
    AGENT_ASSUMPTION = "AGENT_ASSUMPTION"


class SearchResultItem(BaseModel):
    """Normalized search result item across all providers."""
    title: str = Field(..., description="Title of the webpage or result")
    url: str = Field(..., description="Canonical source URL")
    snippet: str = Field(..., description="Descriptive summary or search excerpt")
    domain: str = Field(..., description="Clean root domain")
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    query: Optional[str] = None


class SearchResponse(BaseModel):
    """Batch search response envelope."""
    query: str
    results: List[SearchResultItem] = Field(default_factory=list)
    total_results: int = 0
    provider: str = "mock"
    cached: bool = False


class ExtractedWebpage(BaseModel):
    """Normalized extracted webpage content with security and size metadata."""
    url: str
    final_url: str
    title: str
    text_content: str
    domain: str
    content_length: int
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    cached: bool = False


class EvidenceItem(BaseModel):
    """Structured evidence record ready for database persistence and finding attribution."""
    evidence_id: str
    investigation_id: str
    finding_id: Optional[str] = None
    agent_id: str
    source_title: str
    source_url: str
    source_domain: str
    source_type: EvidenceType = EvidenceType.SEARCH_SNIPPET
    source_excerpt: Optional[str] = None
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    publication_date: Optional[datetime] = None
