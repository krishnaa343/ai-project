from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend.app.core.config import settings
from backend.app.services.llm import llm_manager

router = APIRouter(prefix="/ai", tags=["AI Infrastructure"])


class AIStatusResponse(BaseModel):
    configured_provider: str
    active_model: str
    is_mock: bool
    temperature: float
    max_output_tokens: int
    timeout_seconds: int
    gemini_configured: bool
    openai_configured: bool = False
    status: str


@router.get("/status", response_model=AIStatusResponse)
async def get_ai_status():
    """Returns AI Infrastructure status, configuration, and model limits without exposing secrets."""
    provider_name = llm_manager.provider.provider_name
    return AIStatusResponse(
        configured_provider=provider_name,
        active_model=settings.LLM_MODEL,
        is_mock=(provider_name == "mock"),
        temperature=settings.LLM_TEMPERATURE,
        max_output_tokens=settings.LLM_MAX_OUTPUT_TOKENS,
        timeout_seconds=settings.LLM_TIMEOUT_SECONDS,
        gemini_configured=bool(settings.GEMINI_API_KEY),
        openai_configured=False,
        status="operational"
    )
