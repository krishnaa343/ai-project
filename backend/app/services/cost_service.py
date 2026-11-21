from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from shared.constants import DEFAULT_MODEL_PRICING
from shared.exceptions import ResourceLimitExceededError
from backend.app.core.config import settings
from backend.app.core.logging import logger


class InvestigationUsageRecord(BaseModel):
    """Aggregate token and cost metrics for a single investigation."""
    investigation_id: str
    total_calls: int = 0
    total_prompt_tokens: int = 0
    total_completion_tokens: int = 0
    total_tokens: int = 0
    total_estimated_cost_usd: float = 0.0
    calls_by_agent: Dict[str, int] = Field(default_factory=dict)
    tokens_by_agent: Dict[str, int] = Field(default_factory=dict)


class CostTrackerService:
    """
    Centralized API cost management and safeguard enforcement.
    Prevents runaway agent loops and tracks per-investigation consumption.
    """
    def __init__(self):
        self._investigation_records: Dict[str, InvestigationUsageRecord] = {}

    def get_or_create_record(self, investigation_id: str) -> InvestigationUsageRecord:
        if investigation_id not in self._investigation_records:
            self._investigation_records[investigation_id] = InvestigationUsageRecord(
                investigation_id=investigation_id
            )
        return self._investigation_records[investigation_id]

    def record_usage(
        self,
        investigation_id: str,
        agent_id: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int
    ) -> InvestigationUsageRecord:
        record = self.get_or_create_record(investigation_id)

        # Budget Check Safeguard
        if record.total_calls >= settings.MAX_LLM_CALLS_PER_INVESTIGATION:
            raise ResourceLimitExceededError(
                f"Investigation {investigation_id} exceeded maximum allowed LLM calls ({settings.MAX_LLM_CALLS_PER_INVESTIGATION})."
            )
        
        call_tokens = prompt_tokens + completion_tokens
        if (record.total_tokens + call_tokens) > settings.MAX_TOKENS_PER_INVESTIGATION:
            raise ResourceLimitExceededError(
                f"Investigation {investigation_id} exceeded maximum allowed token limit ({settings.MAX_TOKENS_PER_INVESTIGATION})."
            )

        # Calculate estimated cost
        pricing = DEFAULT_MODEL_PRICING.get(model, {"input_per_million": 0.0, "output_per_million": 0.0})
        cost = (prompt_tokens / 1_000_000.0) * pricing["input_per_million"] + \
               (completion_tokens / 1_000_000.0) * pricing["output_per_million"]

        # Update metrics
        record.total_calls += 1
        record.total_prompt_tokens += prompt_tokens
        record.total_completion_tokens += completion_tokens
        record.total_tokens += call_tokens
        record.total_estimated_cost_usd += round(cost, 6)

        record.calls_by_agent[agent_id] = record.calls_by_agent.get(agent_id, 0) + 1
        record.tokens_by_agent[agent_id] = record.tokens_by_agent.get(agent_id, 0) + call_tokens

        logger.debug(
            f"Usage recorded for {investigation_id} by {agent_id}: "
            f"+{call_tokens} tokens, total cost=${record.total_estimated_cost_usd:.5f}"
        )
        return record


cost_tracker = CostTrackerService()
