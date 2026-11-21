import uuid
from decimal import Decimal
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from shared.constants import DEFAULT_MODEL_PRICING
from shared.exceptions import ResourceLimitExceededError
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.models.llm_usage import LLMUsageRecord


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
    Tracks memory budgets and optionally persists LLM usage records to PostgreSQL.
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
        completion_tokens: int,
        provider: str = "mock",
        db: Optional[Session] = None
    ) -> InvestigationUsageRecord:
        record = self.get_or_create_record(investigation_id)

        # Budget Check Safeguard: Max calls
        if record.total_calls >= settings.MAX_LLM_CALLS_PER_INVESTIGATION:
            raise ResourceLimitExceededError(
                f"Investigation {investigation_id} exceeded maximum allowed LLM calls ({settings.MAX_LLM_CALLS_PER_INVESTIGATION})."
            )
        
        # Budget Check Safeguard: Max tokens
        call_tokens = prompt_tokens + completion_tokens
        if (record.total_tokens + call_tokens) > settings.MAX_TOKENS_PER_INVESTIGATION:
            raise ResourceLimitExceededError(
                f"Investigation {investigation_id} exceeded maximum allowed token limit ({settings.MAX_TOKENS_PER_INVESTIGATION})."
            )

        # Calculate estimated cost
        pricing = DEFAULT_MODEL_PRICING.get(model, {"input_per_million": 0.0, "output_per_million": 0.0})
        cost = (prompt_tokens / 1_000_000.0) * pricing["input_per_million"] + \
               (completion_tokens / 1_000_000.0) * pricing["output_per_million"]

        # Update in-memory metrics
        record.total_calls += 1
        record.total_prompt_tokens += prompt_tokens
        record.total_completion_tokens += completion_tokens
        record.total_tokens += call_tokens
        record.total_estimated_cost_usd += round(cost, 6)

        record.calls_by_agent[agent_id] = record.calls_by_agent.get(agent_id, 0) + 1
        record.tokens_by_agent[agent_id] = record.tokens_by_agent.get(agent_id, 0) + call_tokens

        # Persist to PostgreSQL if database session is provided
        if db is not None:
            try:
                usage_entry = LLMUsageRecord(
                    id=str(uuid.uuid4()),
                    investigation_id=investigation_id,
                    agent_id=agent_id,
                    provider=provider,
                    model=model,
                    input_tokens=prompt_tokens,
                    output_tokens=completion_tokens,
                    total_tokens=call_tokens,
                    estimated_cost=Decimal(str(round(cost, 6))),
                    request_status="SUCCESS"
                )
                db.add(usage_entry)
                db.commit()
                logger.debug(f"Persisted LLMUsageRecord {usage_entry.id} for {investigation_id}")
            except Exception as e:
                logger.warning(f"Could not persist LLMUsageRecord to database: {e}")
                db.rollback()

        return record


cost_tracker = CostTrackerService()
