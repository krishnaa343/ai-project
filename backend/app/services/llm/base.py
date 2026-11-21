from abc import ABC, abstractmethod
from typing import Optional, Type, TypeVar
from pydantic import BaseModel
from backend.app.services.llm.response_models import LLMResponse
from shared.constants import DEFAULT_MODEL_PRICING

T = TypeVar("T", bound=BaseModel)


class BaseLLMProvider(ABC):
    """
    Abstract interface for all NEXUS LLM provider implementations.
    Enforces a standardized contract across text generation, structured JSON,
    error wrapping, and deterministic cost estimation.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Identifier of the provider (e.g. 'mock', 'openai')."""
        pass

    @abstractmethod
    async def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        """Generate unstructured completion."""
        pass

    @abstractmethod
    async def generate_structured(
        self,
        prompt: str,
        response_model: Type[T],
        system_instruction: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        """Generate and validate a structured response conforming to response_model."""
        pass

    def estimate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        """Compute estimated USD cost based on configured rates."""
        pricing = DEFAULT_MODEL_PRICING.get(model, {"input_per_million": 0.0, "output_per_million": 0.0})
        cost = (prompt_tokens / 1_000_000.0) * pricing["input_per_million"] + \
               (completion_tokens / 1_000_000.0) * pricing["output_per_million"]
        return round(cost, 6)
