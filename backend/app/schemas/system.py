from pydantic import BaseModel
from typing import Optional


class HealthResponse(BaseModel):
    status: str = "healthy"
    application: str = "NEXUS"
    version: str = "1.0.0"
    environment: str
    database_configured: bool
    database_connected: bool
    database_details: str
    qdrant_configured: bool
    llm_provider: str
