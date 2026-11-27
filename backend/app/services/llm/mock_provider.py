import json
from typing import Optional, Type, TypeVar, List, Dict
from pydantic import BaseModel, ValidationError

from backend.app.services.llm.base import BaseLLMProvider
from backend.app.services.llm.response_models import LLMResponse, LLMUsage
from backend.app.services.llm.exceptions import LLMStructuredOutputError, LLMTimeoutError, LLMError
from backend.app.core.logging import logger

T = TypeVar("T", bound=BaseModel)


class MockLLMProvider(BaseLLMProvider):
    """
    Deterministic Mock LLM Provider.
    Zero external network calls, zero API credit consumption.
    Allows complete testing of multi-agent and orchestration workflows.
    """

    def __init__(
        self,
        model_name: str = "mock-deterministic",
        simulate_timeout: bool = False,
        simulate_error: bool = False,
    ):
        self._model = model_name
        self.simulate_timeout = simulate_timeout
        self.simulate_error = simulate_error

    @property
    def provider_name(self) -> str:
        return "mock"

    async def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        if self.simulate_timeout:
            raise LLMTimeoutError("Simulated LLM call timeout")
        if self.simulate_error:
            raise LLMError("Simulated LLM provider service outage")

        logger.info(f"[MockLLM] generate_text for agent '{agent_id}' on investigation '{investigation_id}'")
        prompt_tokens = max(10, len(prompt.split()) * 2)
        completion_tokens = 40

        usage = LLMUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            estimated_cost_usd=0.0,
            model=self._model,
            provider="mock"
        )

        content = f"[SIMULATED_REASONING] Domain analysis generated for: {prompt[:120]}..."
        return LLMResponse(
            content=content,
            parsed=None,
            usage=usage,
            cached=False,
            provider="mock",
            model=self._model
        )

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
        if self.simulate_timeout:
            raise LLMTimeoutError("Simulated LLM call timeout")
        if self.simulate_error:
            raise LLMError("Simulated LLM provider service outage")

        logger.info(f"[MockLLM] generate_structured ({response_model.__name__}) for agent '{agent_id}'")
        
        def _mock_val(ann, default=None):
            if default is not None and str(type(default)) != "<class 'pydantic_core._pydantic_core.PydanticUndefinedType'>":
                return default
            if ann == str or (hasattr(ann, "__name__") and ann.__name__ == "str"):
                return "Simulated analysis finding"
            if ann in (int, float) or (hasattr(ann, "__name__") and ann.__name__ in ("int", "float")):
                return 100 if ann == int else 0.85
            if ann == bool or (hasattr(ann, "__name__") and ann.__name__ == "bool"):
                return True
            origin = getattr(ann, "__origin__", None)
            args = getattr(ann, "__args__", ())
            if origin in (list, List):
                if args and isinstance(args[0], type) and issubclass(args[0], BaseModel):
                    return [_mock_model(args[0])]
                if args and (args[0] == str or getattr(args[0], "__name__", "") == "str"):
                    return ["Observation Alpha", "Observation Beta"]
                if args and origin in (dict, Dict):
                    return [{"metric": "val"}]
                return []
            if origin in (dict, Dict):
                return {"metric": "simulated_value"}
            if isinstance(ann, type) and issubclass(ann, BaseModel):
                return _mock_model(ann)
            return None

        def _mock_model(model_cls):
            data = {}
            for fname, ffield in model_cls.model_fields.items():
                data[fname] = _mock_val(ffield.annotation, getattr(ffield, "default", None))
            return data

        mock_data = _mock_model(response_model)

        try:
            parsed_instance = response_model.model_validate(mock_data)
        except ValidationError as e:
            raise LLMStructuredOutputError(f"Mock validation failed for {response_model.__name__}: {e}")

        prompt_tokens = max(20, len(prompt.split()) * 2)
        completion_tokens = 60
        usage = LLMUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            estimated_cost_usd=0.0,
            model=self._model,
            provider="mock"
        )

        return LLMResponse(
            content=json.dumps(mock_data),
            parsed=parsed_instance,
            usage=usage,
            cached=False,
            provider="mock",
            model=self._model
        )
