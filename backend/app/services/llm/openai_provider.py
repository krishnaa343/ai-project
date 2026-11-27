import json
from typing import Optional, Type, TypeVar
from pydantic import BaseModel, ValidationError

from backend.app.services.llm.base import BaseLLMProvider
from backend.app.services.llm.response_models import LLMResponse, LLMUsage
from backend.app.services.llm.exceptions import (
    LLMConfigurationError,
    LLMTimeoutError,
    LLMError,
    LLMStructuredOutputError
)
from backend.app.core.config import settings
from backend.app.core.logging import logger

T = TypeVar("T", bound=BaseModel)


class OpenAIProvider(BaseLLMProvider):
    """
    OpenAI API Provider implementation.
    Optional and only activated when OPENAI_API_KEY is configured.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        timeout: Optional[int] = None,
    ):
        if api_key is not None:
            self.api_key = api_key
        else:
            self.api_key = settings.OPENAI_API_KEY

        if not self.api_key:
            raise LLMConfigurationError("OPENAI_API_KEY must be provided to use OpenAIProvider")

        self.model_name = model_name or settings.LLM_MODEL or "gpt-4o-mini"
        self.timeout = timeout or settings.LLM_TIMEOUT_SECONDS

        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=self.api_key, timeout=self.timeout)
        except ImportError:
            raise LLMConfigurationError("The 'openai' library is required to use OpenAIProvider")

    @property
    def provider_name(self) -> str:
        return "openai"

    async def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
        max_t = max_tokens or settings.LLM_MAX_OUTPUT_TOKENS

        try:
            res = await self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temp,
                max_tokens=max_t,
            )
            choice = res.choices[0]
            content = choice.message.content or ""
            usage_raw = res.usage

            prompt_tokens = usage_raw.prompt_tokens if usage_raw else 0
            completion_tokens = usage_raw.completion_tokens if usage_raw else 0
            total_tokens = usage_raw.total_tokens if usage_raw else (prompt_tokens + completion_tokens)
            cost = self.estimate_cost(self.model_name, prompt_tokens, completion_tokens)

            usage = LLMUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                estimated_cost_usd=cost,
                model=self.model_name,
                provider="openai"
            )

            return LLMResponse(
                content=content,
                parsed=None,
                usage=usage,
                cached=False,
                provider="openai",
                model=self.model_name
            )
        except Exception as e:
            logger.error(f"OpenAI generate_text error: {e}")
            raise LLMError(f"OpenAI error: {str(e)}")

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
        # Prompt model with JSON schema enforcement instruction
        schema_json = json.dumps(response_model.model_json_schema())
        augmented_system = (
            f"{system_instruction or 'You are an enterprise AI analyst.'}\n"
            f"You MUST respond ONLY with valid JSON conforming to this schema:\n{schema_json}"
        )

        text_response = await self.generate_text(
            prompt=prompt,
            system_instruction=augmented_system,
            temperature=temperature or 0.1,
            max_tokens=max_tokens,
            investigation_id=investigation_id,
            agent_id=agent_id
        )

        try:
            # Parse JSON
            raw_text = text_response.content.strip()
            if raw_text.startswith("```json"):
                raw_text = raw_text[7:]
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
            raw_text = raw_text.strip()

            parsed_data = json.loads(raw_text)
            validated_obj = response_model.model_validate(parsed_data)
            text_response.parsed = validated_obj
            return text_response
        except (json.JSONDecodeError, ValidationError) as err:
            logger.warning(f"Failed to validate structured output for {response_model.__name__}: {err}")
            raise LLMStructuredOutputError(f"Invalid structured JSON response: {err}")
