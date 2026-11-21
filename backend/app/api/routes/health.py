from fastapi import APIRouter
from backend.app.schemas.system import HealthResponse
from backend.app.core.config import settings

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def get_health():
    """
    Health check endpoint reporting application and configuration status.
    Does not falsely claim external services are connected when not verified.
    """
    return HealthResponse(
        status="healthy",
        application=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database_configured=bool(settings.DATABASE_URL),
        qdrant_configured=bool(settings.QDRANT_URL),
        llm_provider=settings.LLM_PROVIDER
    )
