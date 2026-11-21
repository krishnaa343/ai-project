from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field

from shared.schemas import BusinessInput, AgentStatus
from backend.app.core.logging import logger

router = APIRouter(prefix="/investigations", tags=["Investigations"])


class InvestigationResponse(BaseModel):
    investigation_id: str
    business_input: BusinessInput
    status: str
    created_at: datetime
    agents_assigned: List[str]
    total_findings_count: int


# In-memory store for Phase 1 verification prior to Phase 2 PostgreSQL persistence
_IN_MEMORY_INVESTIGATIONS: dict = {}


@router.get("", response_model=List[InvestigationResponse])
async def list_investigations():
    """Returns list of investigations. Empty state by default without fake data."""
    return list(_IN_MEMORY_INVESTIGATIONS.values())


@router.post("", response_model=InvestigationResponse, status_code=status.HTTP_201_CREATED)
async def create_investigation(payload: BusinessInput):
    """
    Registers a new business feasibility investigation.
    Validates input and sets initial pending status for agent orchestration.
    """
    investigation_id = str(uuid.uuid4())
    logger.info(f"Creating new investigation {investigation_id} for '{payload.idea_name}'")
    
    item = InvestigationResponse(
        investigation_id=investigation_id,
        business_input=payload,
        status="PENDING_DISPATCH",
        created_at=datetime.now(timezone.utc),
        agents_assigned=[
            "agent_1_market_customer",
            "agent_2_competitor_strategic",
            "agent_3_financial_feasibility",
            "agent_4_operational_regulatory"
        ],
        total_findings_count=0
    )
    _IN_MEMORY_INVESTIGATIONS[investigation_id] = item
    return item


@router.get("/{investigation_id}", response_model=InvestigationResponse)
async def get_investigation(investigation_id: str):
    """Fetch investigation details by ID."""
    if investigation_id not in _IN_MEMORY_INVESTIGATIONS:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return _IN_MEMORY_INVESTIGATIONS[investigation_id]
