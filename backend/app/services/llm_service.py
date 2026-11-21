from typing import Optional, Type, TypeVar
from pydantic import BaseModel
from backend.app.services.llm import llm_manager, LLMResponse, LLMUsage, BaseLLMProvider

T = TypeVar("T", bound=BaseModel)


class BaseLLMService:
    """Backward-compatible facade forwarding to centralized LLMManager."""
    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        return await llm_manager.generate_text(
            prompt=prompt,
            system_instruction=system_instruction,
            temperature=temperature,
            max_tokens=max_tokens,
            investigation_id=investigation_id,
            agent_id=agent_id
        )

    async def generate_structured(
        self,
        prompt: str,
        response_model: Type[T],
        system_instruction: Optional[str] = None,
        temperature: float = 0.1,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        return await llm_manager.generate_structured(
            prompt=prompt,
            response_model=response_model,
            system_instruction=system_instruction,
            temperature=temperature,
            investigation_id=investigation_id,
            agent_id=agent_id
        )


def get_llm_service() -> BaseLLMService:
    """Backward compatibility provider injector."""
    return BaseLLMService()
