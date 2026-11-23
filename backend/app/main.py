from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.middleware.error_handler import (
    nexus_exception_handler,
    global_unhandled_exception_handler
)
from shared.exceptions import NexusBaseException
from backend.app.api.routes import (
    health,
    investigations,
    agents,
    agent_market,
    agent_competitor,
    agent_financial,
    agent_operational,
    orchestrator_routes,
    reporting_routes,
    ai_status,
    research_status,
    usage,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle hooks."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION} ({settings.APP_ENV})")
    logger.info(f"LLM Provider: {settings.LLM_PROVIDER} | Model: {settings.LLM_MODEL}")
    logger.info(f"Search Provider: {settings.SEARCH_PROVIDER}")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}")


app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-Agent Business Intelligence & Strategic Decision Support System API",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# CORS configuration
origins = [
    settings.FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
app.add_exception_handler(NexusBaseException, nexus_exception_handler)
app.add_exception_handler(Exception, global_unhandled_exception_handler)

# API Routers with v1 prefix
app.include_router(health.router, prefix="/api/v1")
app.include_router(investigations.router, prefix="/api/v1")
app.include_router(agents.router, prefix="/api/v1")
app.include_router(agent_market.router, prefix="/api/v1")
app.include_router(agent_competitor.router, prefix="/api/v1")
app.include_router(agent_financial.router, prefix="/api/v1")
app.include_router(agent_operational.router, prefix="/api/v1")
app.include_router(orchestrator_routes.router, prefix="/api/v1")
app.include_router(reporting_routes.router, prefix="/api/v1")
app.include_router(ai_status.router, prefix="/api/v1")
app.include_router(research_status.router, prefix="/api/v1")
app.include_router(usage.router, prefix="/api/v1")
