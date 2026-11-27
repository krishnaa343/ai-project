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
from backend.app.models.evidence_source import EvidenceSource
from backend.app.models.llm_usage import LLMUsageRecord
from backend.app.core.config import settings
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


class SpecialistDiagnostic(BaseModel):
    agent_id: str
    agent_name: str
    provider_used: str
    model_name: str
    execution_status: str
    duration_ms: Optional[int] = None
    tokens_used: int = 0
    evidence_count: int = 0
    traceable_urls_count: int = 0
    error_details: Optional[str] = None


class InvestigationDiagnosticsResponse(BaseModel):
    investigation_id: str
    investigation_reference: str
    active_llm_provider: str
    active_search_provider: str
    configured_model_name: str
    is_mock_mode: bool
    live_vs_mock_indicator: str
    specialists: List[SpecialistDiagnostic]
    total_evidence_count: int
    total_tokens_consumed: int


AGENT_NAME_MAP = {
    "agent_1_market_customer": "Market & Customer Intelligence",
    "agent_2_competitor_strategic": "Competitor & Strategic Intelligence",
    "agent_3_financial_feasibility": "Financial Feasibility & Investment",
    "agent_4_operational_regulatory": "Operational & Regulatory Intelligence"
}


@router.get("/{investigation_id}/diagnostics", response_model=InvestigationDiagnosticsResponse)
async def get_investigation_diagnostics(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """
    Returns technical API execution diagnostics for an investigation.
    Shows real API provider status (Gemini + Tavily), durations, token counts,
    and traceable evidence per specialist agent.
    """
    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    is_mock = settings.is_mock_mode()
    llm_prov = "MOCK PROVIDER" if is_mock else "Google Gemini API"
    search_prov = "MOCK PROVIDER" if is_mock else "Tavily Search API"
    model_name = settings.GEMINI_MODEL or "gemini-flash-lite-latest"

    specialist_keys = [
        "agent_1_market_customer",
        "agent_2_competitor_strategic",
        "agent_3_financial_feasibility",
        "agent_4_operational_regulatory"
    ]

    exec_map = {e.agent_id: e for e in inv.agent_executions} if inv.agent_executions else {}
    evidence_list = inv.evidence_sources if inv.evidence_sources else []
    llm_records = inv.llm_usage_records if inv.llm_usage_records else []

    specialists: List[SpecialistDiagnostic] = []
    total_tokens = 0

    for a_id in specialist_keys:
        e = exec_map.get(a_id)
        a_ev = [ev for ev in evidence_list if ev.agent_id == a_id]
        a_tokens = sum(r.total_tokens for r in llm_records if r.agent_id == a_id)
        total_tokens += a_tokens

        duration = None
        if e and e.started_at and e.completed_at:
            duration = int((e.completed_at - e.started_at).total_seconds() * 1000)

        # Determine real execution status
        if not e or e.execution_status == "PENDING":
            status_text = "NOT EXECUTED"
        elif e.execution_status == "FAILED":
            status_text = "FAILED"
        elif is_mock:
            status_text = "MOCK / TEST MODE"
        elif e.execution_status == "COMPLETED":
            status_text = "LIVE SUCCESS"
        else:
            status_text = e.execution_status

        specialists.append(
            SpecialistDiagnostic(
                agent_id=a_id,
                agent_name=AGENT_NAME_MAP.get(a_id, a_id),
                provider_used=f"{llm_prov} + {search_prov}",
                model_name=model_name,
                execution_status=status_text,
                duration_ms=duration,
                tokens_used=a_tokens,
                evidence_count=len(a_ev),
                traceable_urls_count=len([ev for ev in a_ev if ev.source_url and ev.source_url.startswith("http")]),
                error_details=e.error_message if e and e.error_message else None
            )
        )

    return InvestigationDiagnosticsResponse(
        investigation_id=inv.id,
        investigation_reference=inv.investigation_reference,
        active_llm_provider=llm_prov,
        active_search_provider=search_prov,
        configured_model_name=model_name,
        is_mock_mode=is_mock,
        live_vs_mock_indicator="MOCK MODE (SYNTHETIC BENCHMARKS)" if is_mock else "LIVE PRODUCTION (GEMINI + TAVILY)",
        specialists=specialists,
        total_evidence_count=len(evidence_list),
        total_tokens_consumed=total_tokens
    )

