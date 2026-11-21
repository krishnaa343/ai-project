from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import Optional, Dict
from backend.app.services.cost_service import cost_tracker
from backend.app.core.config import settings

router = APIRouter(prefix="/usage", tags=["Usage & Cost"])


class CostUsageSummaryResponse(BaseModel):
    investigation_id: Optional[str] = None
    total_calls: int
    total_prompt_tokens: int
    total_completion_tokens: int
    total_tokens: int
    total_estimated_cost_usd: float
    max_calls_limit: int
    max_tokens_limit: int
    calls_by_agent: Dict[str, int]
    tokens_by_agent: Dict[str, int]


@router.get("/summary", response_model=CostUsageSummaryResponse)
async def get_usage_summary(investigation_id: Optional[str] = Query(None)):
    """Returns aggregated or per-investigation LLM token usage and cost tracking metrics."""
    if investigation_id:
        rec = cost_tracker.get_or_create_record(investigation_id)
        return CostUsageSummaryResponse(
            investigation_id=investigation_id,
            total_calls=rec.total_calls,
            total_prompt_tokens=rec.total_prompt_tokens,
            total_completion_tokens=rec.total_completion_tokens,
            total_tokens=rec.total_tokens,
            total_estimated_cost_usd=rec.total_estimated_cost_usd,
            max_calls_limit=settings.MAX_LLM_CALLS_PER_INVESTIGATION,
            max_tokens_limit=settings.MAX_TOKENS_PER_INVESTIGATION,
            calls_by_agent=rec.calls_by_agent,
            tokens_by_agent=rec.tokens_by_agent
        )

    # Global aggregate
    total_calls = sum(r.total_calls for r in cost_tracker._investigation_records.values())
    total_prompt = sum(r.total_prompt_tokens for r in cost_tracker._investigation_records.values())
    total_completion = sum(r.total_completion_tokens for r in cost_tracker._investigation_records.values())
    total_tokens = sum(r.total_tokens for r in cost_tracker._investigation_records.values())
    total_cost = sum(r.total_estimated_cost_usd for r in cost_tracker._investigation_records.values())

    return CostUsageSummaryResponse(
        investigation_id=None,
        total_calls=total_calls,
        total_prompt_tokens=total_prompt,
        total_completion_tokens=total_completion,
        total_tokens=total_tokens,
        total_estimated_cost_usd=round(total_cost, 6),
        max_calls_limit=settings.MAX_LLM_CALLS_PER_INVESTIGATION,
        max_tokens_limit=settings.MAX_TOKENS_PER_INVESTIGATION,
        calls_by_agent={},
        tokens_by_agent={}
    )
