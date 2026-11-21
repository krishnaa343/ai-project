from typing import Any, Optional, Dict
from pydantic import BaseModel, Field


class LLMUsage(BaseModel):
    """Token metrics and estimated financial cost for a single LLM invocation."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    model: str = ""
    provider: str = ""


class LLMResponse(BaseModel):
    """Normalized response envelope returned by any LLM provider."""
    content: str
    parsed: Optional[Any] = None
    usage: LLMUsage = Field(default_factory=LLMUsage)
    cached: bool = False
    provider: str = ""
    model: str = ""
