from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from shared.constants import DEFAULT_MODEL_PRICING
from backend.app.core.config import settings
from backend.app.core.logging import logger


class LLMUsage(BaseModel):
    """Tracks token metrics and estimated costs per call/investigation."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    model: str = ""
    provider: str = ""


class LLMResponse(BaseModel):
    """Normalized response envelope from LLM."""
    content: str
    parsed: Optional[Any] = None
    usage: LLMUsage = Field(default_factory=LLMUsage)
    cached: bool = False


class BaseLLMService(ABC):
    """
    Abstract interface for centralized LLM interaction.
    Shared across all specialist agents to prevent fragmented clients,
    enforce token monitoring, budget safeguards, and mock execution.
    """

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        """Generate unstructured text response."""
        pass

    @abstractmethod
    async def generate_structured(
        self,
        prompt: str,
        response_model: type[BaseModel],
        system_instruction: Optional[str] = None,
        temperature: float = 0.1,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        """Generate structured response conforming to a Pydantic model."""
        pass

    def estimate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        """Calculate estimated cost using configurable pricing."""
        pricing = DEFAULT_MODEL_PRICING.get(model, {"input_per_million": 0.0, "output_per_million": 0.0})
        cost = (prompt_tokens / 1_000_000.0) * pricing["input_per_million"] + \
               (completion_tokens / 1_000_000.0) * pricing["output_per_million"]
        return round(cost, 6)


class MockLLMService(BaseLLMService):
    """
    Deterministic Mock LLM Service for Phase 1 testing and cost-free development.
    Guarantees no external API credits are consumed.
    """
    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        logger.info(f"[MockLLM] generate called by {agent_id or 'unknown'} for investigation {investigation_id or 'none'}")
        simulated_prompt_tokens = len(prompt.split()) * 2
        simulated_completion_tokens = 30
        usage = LLMUsage(
            prompt_tokens=simulated_prompt_tokens,
            completion_tokens=simulated_completion_tokens,
            total_tokens=simulated_prompt_tokens + simulated_completion_tokens,
            estimated_cost_usd=0.0,
            model="mock-deterministic",
            provider="mock"
        )
        return LLMResponse(
            content=f"[MOCK_RESPONSE] Reasoning analysis completed for: {prompt[:80]}...",
            usage=usage,
            cached=False
        )

    async def generate_structured(
        self,
        prompt: str,
        response_model: type[BaseModel],
        system_instruction: Optional[str] = None,
        temperature: float = 0.1,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        logger.info(f"[MockLLM] generate_structured called by {agent_id} with schema {response_model.__name__}")
        usage = LLMUsage(
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150,
            estimated_cost_usd=0.0,
            model="mock-deterministic",
            provider="mock"
        )
        return LLMResponse(
            content="{}",
            parsed=None,
            usage=usage
        )


def get_llm_service() -> BaseLLMService:
    """Dependency injector providing the configured LLM service."""
    # In Phase 1, we default safely to MockLLMService to strictly prevent credit consumption
    return MockLLMService()
