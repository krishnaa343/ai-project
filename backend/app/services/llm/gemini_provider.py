import asyncio
import json
import re
from typing import Optional, Type, TypeVar
import httpx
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


class GeminiProvider(BaseLLMProvider):
    """
    Google Gemini API Provider implementation for NEXUS.
    Communicates with generativelanguage.googleapis.com REST endpoint using httpx.AsyncClient.
    Provides robust text generation and structured JSON extraction conforming to Pydantic schemas,
    with built-in exponential backoff retry for transient Google API capacity spikes (503/429).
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
            self.api_key = settings.GEMINI_API_KEY

        if not self.api_key:
            raise LLMConfigurationError("GEMINI_API_KEY must be provided to use GeminiProvider")

        # Resolve model name and normalize any leading prefix
        self.model_name = model_name or settings.LLM_MODEL or "gemini-flash-lite-latest"
        if self.model_name.startswith("models/"):
            self.model_name = self.model_name[7:]

        self.timeout = timeout or settings.LLM_TIMEOUT_SECONDS

    @property
    def provider_name(self) -> str:
        return "gemini"

    def _build_url(self) -> str:
        return f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"

    async def _send_request(self, payload: dict) -> dict:
        """Sends HTTP request to Gemini endpoint with exponential backoff on transient errors."""
        url = self._build_url()
        max_retries = 3
        backoff_delays = [2.0, 4.0, 6.0]

        async with httpx.AsyncClient(timeout=float(self.timeout)) as client:
            for attempt in range(max_retries + 1):
                try:
                    res = await client.post(url, json=payload)
                    if res.status_code == 200:
                        return res.json()

                    # 503 (high demand) or 429 (rate limit) are transient on Google Cloud
                    if res.status_code in (503, 429) and attempt < max_retries:
                        delay = backoff_delays[attempt]
                        logger.warning(
                            f"Gemini API returned HTTP {res.status_code} ({res.text[:120]}). "
                            f"Retrying in {delay}s (attempt {attempt + 1}/{max_retries})..."
                        )
                        await asyncio.sleep(delay)
                        continue

                    raise LLMError(f"Gemini API returned HTTP {res.status_code}: {res.text}")
                except httpx.TimeoutException:
                    if attempt < max_retries:
                        await asyncio.sleep(2.0)
                        continue
                    raise LLMTimeoutError(f"Gemini API request timed out after {self.timeout}s")
                except (LLMError, LLMTimeoutError):
                    raise
                except Exception as e:
                    if attempt < max_retries:
                        await asyncio.sleep(2.0)
                        continue
                    raise LLMError(f"Gemini API execution error: {str(e)}")

    async def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        investigation_id: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> LLMResponse:
        temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
        max_t = max_tokens or settings.LLM_MAX_OUTPUT_TOKENS

        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": temp,
                "maxOutputTokens": max_t,
            }
        }
        if system_instruction:
            payload["system_instruction"] = {
                "parts": [{"text": system_instruction}]
            }

        try:
            data = await self._send_request(payload)
            candidates = data.get("candidates", [])
            if not candidates:
                raise LLMError(f"Gemini returned empty candidates. Raw response: {data}")

            content = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")

            usage_meta = data.get("usageMetadata", {})
            prompt_tokens = usage_meta.get("promptTokenCount", 0)
            completion_tokens = usage_meta.get("candidatesTokenCount", 0)
            total_tokens = usage_meta.get("totalTokenCount", prompt_tokens + completion_tokens)
            cost = self.estimate_cost(self.model_name, prompt_tokens, completion_tokens)

            usage = LLMUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                estimated_cost_usd=cost,
                model=self.model_name,
                provider="gemini"
            )

            return LLMResponse(
                content=content,
                parsed=None,
                usage=usage,
                cached=False,
                provider="gemini",
                model=self.model_name,
                investigation_id=investigation_id,
                agent_id=agent_id
            )
        except (LLMError, LLMTimeoutError, LLMConfigurationError):
            raise
        except Exception as e:
            logger.error(f"Gemini generate_text unexpected error: {e}")
            raise LLMError(f"Gemini API execution error: {str(e)}")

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
        temp = temperature if temperature is not None else 0.1
        max_t = max_tokens or settings.LLM_MAX_OUTPUT_TOKENS

        schema_json = json.dumps(response_model.model_json_schema())
        structured_prompt = (
            f"{prompt}\n\n"
            f"CRITICAL: Output ONLY valid JSON matching this schema:\n{schema_json}\n"
            "Do not output markdown explanations or preambles."
        )

        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": structured_prompt}]
                }
            ],
            "generationConfig": {
                "temperature": temp,
                "maxOutputTokens": max_t,
                "responseMimeType": "application/json"
            }
        }
        if system_instruction:
            payload["system_instruction"] = {
                "parts": [{"text": system_instruction}]
            }

        try:
            data = await self._send_request(payload)
            candidates = data.get("candidates", [])
            if not candidates:
                raise LLMError(f"Gemini returned empty candidates. Raw response: {data}")

            content = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")

            # Strip potential markdown fences
            clean_content = content.strip()
            if clean_content.startswith("```json"):
                clean_content = clean_content[7:]
            elif clean_content.startswith("```"):
                clean_content = clean_content[3:]
            if clean_content.endswith("```"):
                clean_content = clean_content[:-3]
            clean_content = clean_content.strip()

            try:
                parsed_instance = response_model.model_validate_json(clean_content)
            except ValidationError as ve:
                logger.error(f"Failed to validate Gemini JSON with {response_model.__name__}: {ve}\nRaw: {clean_content[:300]}")
                raise LLMStructuredOutputError(f"Gemini output does not conform to schema {response_model.__name__}: {ve}")

            usage_meta = data.get("usageMetadata", {})
            prompt_tokens = usage_meta.get("promptTokenCount", 0)
            completion_tokens = usage_meta.get("candidatesTokenCount", 0)
            total_tokens = usage_meta.get("totalTokenCount", prompt_tokens + completion_tokens)
            cost = self.estimate_cost(self.model_name, prompt_tokens, completion_tokens)

            usage = LLMUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                estimated_cost_usd=cost,
                model=self.model_name,
                provider="gemini"
            )

            return LLMResponse(
                content=clean_content,
                parsed=parsed_instance,
                usage=usage,
                cached=False,
                provider="gemini",
                model=self.model_name,
                investigation_id=investigation_id,
                agent_id=agent_id
            )
        except (LLMError, LLMTimeoutError, LLMConfigurationError, LLMStructuredOutputError):
            raise
        except Exception as e:
            logger.error(f"Gemini generate_structured unexpected error: {e}")
            raise LLMError(f"Gemini API execution error: {str(e)}")
