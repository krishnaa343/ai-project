from fastapi import APIRouter, HTTPException, status
from backend.app.schemas.system import HealthResponse
from backend.app.core.config import settings
from backend.app.database.session import check_database_connection

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def get_health():
    """
    Liveness health check endpoint reporting actual application and database connectivity.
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


@router.get("/ready", status_code=status.HTTP_200_OK)
async def get_readiness():
    """
    Readiness probe endpoint for container orchestrators (Docker / Kubernetes).
    Returns 200 OK when live PostgreSQL connection is active and responsive.
    Returns 503 SERVICE UNAVAILABLE if configured database is unreachable.
    """
    db_status = check_database_connection()
    if db_status["configured"] and not db_status["connected"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection unavailable: {db_status['details']}"
        )
    return {
        "status": "ready",
        "database_connected": db_status["connected"],
        "environment": settings.APP_ENV,
        "version": settings.APP_VERSION
    }
