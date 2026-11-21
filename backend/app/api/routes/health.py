from fastapi import APIRouter
from backend.app.schemas.system import HealthResponse
from backend.app.core.config import settings
from backend.app.database.session import check_database_connection

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def get_health():
    """
    Health check endpoint reporting actual application and database connectivity.
    Does NOT falsely report PostgreSQL as connected if verification fails.
    """
    db_status = check_database_connection()

    return HealthResponse(
        status="healthy" if (not db_status["configured"] or db_status["connected"]) else "degraded",
        application=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database_configured=db_status["configured"],
        database_connected=db_status["connected"],
        database_details=db_status["details"],
        qdrant_configured=bool(settings.QDRANT_URL),
        llm_provider=settings.LLM_PROVIDER
    )
