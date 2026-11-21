from typing import Optional, Type, TypeVar
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.app.services.llm.base import BaseLLMProvider
from backend.app.services.llm.factory import LLMFactory
from backend.app.services.llm.response_models import LLMResponse
from backend.app.services.cost_service import cost_tracker
from backend.app.core.logging import logger

T = TypeVar("T", bound=BaseModel)


class LLMManager:
    """
    Centralized facade used by all 4 agents.
    Dispatches generation to the active provider, enforces investigation cost tracking,
    and guarantees usage persistence.
    """

    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        self._provider = provider or LLMFactory.create_provider()

    @property
    def provider(self) -> BaseLLMProvider:
        return self._provider

    def set_provider(self, provider: BaseLLMProvider):
        """Allows dynamic switching or mock injection in test fixtures."""
        self._provider = provider

    async def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        db: Optional[Session] = None,
    ) -> LLMResponse:
        # Generate response from active provider
        response = await self._provider.generate_text(
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=temperature,
            max_tokens=max_tokens,
            investigation_id=investigation_id,
            agent_id=agent_id
        )

        # Enforce budget safeguards & persist usage if investigation_id given
        if investigation_id:
            cost_tracker.record_usage(
                investigation_id=investigation_id,
                agent_id=agent_id or "unknown",
                model=response.model or self._provider.provider_name,
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                provider=self._provider.provider_name,
                db=db
            )

        return response

    async def generate_structured(
        self,
        prompt: str,
        response_model: Type[T],
        system_instruction: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        db: Optional[Session] = None,
    ) -> LLMResponse:
        response = await self._provider.generate_structured(
            prompt=prompt,
            response_model=response_model,
            system_instruction=system_instruction,
            temperature=temperature,
            max_tokens=max_tokens,
            investigation_id=investigation_id,
            agent_id=agent_id
        )

        if investigation_id:
            cost_tracker.record_usage(
                investigation_id=investigation_id,
                agent_id=agent_id or "unknown",
                model=response.model or self._provider.provider_name,
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                provider=self._provider.provider_name,
                db=db
            )

        return response


# Global singleton instance
llm_manager = LLMManager()


def get_llm_manager() -> LLMManager:
    """Dependency injector for routes and agents."""
    return llm_manager
