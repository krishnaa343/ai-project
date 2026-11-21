import pytest
from pydantic import BaseModel, Field
from typing import List

from backend.app.services.llm.mock_provider import MockLLMProvider
from backend.app.services.llm.openai_provider import OpenAIProvider
from backend.app.services.llm.factory import LLMFactory
from backend.app.services.llm.manager import LLMManager
from backend.app.services.llm.exceptions import (
    LLMTimeoutError,
    LLMError,
    LLMConfigurationError,
    LLMStructuredOutputError
)


class SampleAnalysisModel(BaseModel):
    category: str
    growth_rate: float
    key_drivers: List[str]


@pytest.mark.asyncio
async def test_mock_llm_text_generation():
    provider = MockLLMProvider()
    res = await provider.generate_text(prompt="Assess market demand for commercial drone inspection.")
    assert res.provider == "mock"
    assert "Simulated" in res.content or "SIMULATED" in res.content
    assert res.usage.prompt_tokens > 0
    assert res.usage.estimated_cost_usd == 0.0


@pytest.mark.asyncio
async def test_mock_llm_structured_validation():
    provider = MockLLMProvider()
    res = await provider.generate_structured(
        prompt="Assess market category and key drivers",
        response_model=SampleAnalysisModel
    )
    assert res.parsed is not None
    assert isinstance(res.parsed, SampleAnalysisModel)
    assert res.parsed.growth_rate == 0.85
    assert len(res.parsed.key_drivers) > 0


@pytest.mark.asyncio
async def test_mock_llm_timeout_and_error_simulation():
    timeout_provider = MockLLMProvider(simulate_timeout=True)
    with pytest.raises(LLMTimeoutError):
        await timeout_provider.generate_text(prompt="Test timeout")

    error_provider = MockLLMProvider(simulate_error=True)
    with pytest.raises(LLMError):
        await error_provider.generate_text(prompt="Test failure")


@pytest.mark.asyncio
async def test_openai_provider_missing_key_rejection():
    with pytest.raises(LLMConfigurationError):
        OpenAIProvider(api_key="")


@pytest.mark.asyncio
async def test_llm_manager_investigation_tracking():
    manager = LLMManager(provider=MockLLMProvider())
    res = await manager.generate_text(
        prompt="Synthesize competitive landscape",
        investigation_id="inv-ai-test-1",
        agent_id="agent_1_market_customer"
    )
    assert res.usage.total_tokens > 0
