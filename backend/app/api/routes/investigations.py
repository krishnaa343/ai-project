from fastapi import APIRouter, HTTPException, Depends, Query, status
from typing import List, Optional
from datetime import datetime, timezone
from decimal import Decimal
import uuid

from sqlalchemy.orm import Session
from sqlalchemy import select, desc
from sqlalchemy.exc import SQLAlchemyError

from shared.schemas import BusinessInput, BusinessScale
from backend.app.database.dependencies import get_db
from backend.app.models.investigation import Investigation
from backend.app.models.agent_execution import AgentExecution
from backend.app.core.logging import logger
from pydantic import BaseModel, Field

router = APIRouter(prefix="/investigations", tags=["Investigations"])


class InvestigationResponse(BaseModel):
    investigation_id: str
    investigation_reference: str
    business_input: BusinessInput
    status: str
    created_at: datetime
    agents_assigned: List[str]
    total_findings_count: int


def _model_to_response(inv: Investigation) -> InvestigationResponse:
    """Helper converting an ORM Investigation instance to standardized API schema."""
    assigned = [exec_item.agent_id for exec_item in inv.agent_executions] if inv.agent_executions else [
        "agent_1_market_customer",
        "agent_2_competitor_strategic",
        "agent_3_financial_feasibility",
        "agent_4_operational_regulatory"
    ]
    
    business_input = BusinessInput(
        idea_name=inv.business_name,
        description=inv.business_description,
        target_location=inv.target_location,
        available_investment=float(inv.investment_budget),
        business_category=inv.business_category,
        expected_scale=BusinessScale(inv.expected_business_scale),
        target_audience=inv.target_audience
    )

    return InvestigationResponse(
        investigation_id=inv.id,
        investigation_reference=inv.investigation_reference,
        business_input=business_input,
        status=inv.investigation_status,
        created_at=inv.created_at,
        agents_assigned=assigned,
        total_findings_count=len(inv.findings) if inv.findings else 0
    )


@router.get("", response_model=List[InvestigationResponse])
async def list_investigations(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    List investigations persisted in PostgreSQL with pagination.
    Returns empty list if no records exist (no fabricated data).
    """
    stmt = (
        select(Investigation)
        .order_by(desc(Investigation.created_at))
        .offset(skip)
        .limit(limit)
    )
    records = db.scalars(stmt).unique().all()
    return [_model_to_response(r) for r in records]


@router.post("", response_model=InvestigationResponse, status_code=status.HTTP_201_CREATED)
async def create_investigation(
    payload: BusinessInput,
    db: Session = Depends(get_db)
):
    """
    Persists a new business feasibility investigation into PostgreSQL.
    Initializes execution records for the four specialist agents.
    """
    inv_id = str(uuid.uuid4())
    ref = f"INV-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    logger.info(f"Persisting investigation {ref} ({inv_id}) for '{payload.idea_name}'")

    inv = Investigation(
        id=inv_id,
        investigation_reference=ref,
        business_name=payload.idea_name,
        business_description=payload.description,
        target_location=payload.target_location,
        business_category=payload.business_category,
        investment_budget=Decimal(str(payload.available_investment)),
        investment_currency="USD",
        expected_business_scale=payload.expected_scale.value,
        target_audience=payload.target_audience,
        investigation_status="PENDING_DISPATCH",
    )

    # Initialize agent execution tracking records for all 4 agents
    specialist_agents = [
        "agent_1_market_customer",
        "agent_2_competitor_strategic",
        "agent_3_financial_feasibility",
        "agent_4_operational_regulatory"
    ]
    for agent_id in specialist_agents:
        inv.agent_executions.append(
            AgentExecution(
                id=str(uuid.uuid4()),
                agent_id=agent_id,
                execution_status="PENDING",
                current_task="Awaiting LangGraph orchestration dispatch"
            )
        )

    db.add(inv)
    db.commit()
    db.refresh(inv)

    return _model_to_response(inv)


@router.get("/{investigation_id}", response_model=InvestigationResponse)
async def get_investigation(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Retrieve an individual investigation from PostgreSQL by ID."""
    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return _model_to_response(inv)
