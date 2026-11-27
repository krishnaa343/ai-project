from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select

from backend.app.database.dependencies import get_db
from backend.app.models.investigation import Investigation
from backend.app.models.agent_execution import AgentExecution
from backend.app.models.agent_finding import AgentFindingModel
from backend.app.models.evidence_source import EvidenceSource
from shared.schemas import BusinessInput, BusinessScale, AgentFinding
from shared.constants import AGENT_OPERATIONAL
from agents.operational_regulatory import (
    OperationalRegulatoryAgent,
    OperationalFeasibilityReport,
    OperationalRiskItem,
    LaunchMilestone,
)
from backend.app.core.logging import logger

router = APIRouter(prefix="/investigations/{investigation_id}/agents/operational", tags=["Agent 4: Operational & Regulatory"])

_GENERATED_OPERATIONAL_REPORTS: Dict[str, OperationalFeasibilityReport] = {}


def _get_business_input(inv: Investigation) -> BusinessInput:
    return BusinessInput(
        idea_name=inv.business_name,
        description=inv.business_description,
        target_location=inv.target_location,
        available_investment=float(inv.investment_budget),
        business_category=inv.business_category,
        expected_scale=BusinessScale(inv.expected_business_scale),
        target_audience=inv.target_audience
    )


@router.post("/run", response_model=OperationalFeasibilityReport, status_code=status.HTTP_200_OK)
async def run_operational_agent(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """
    Triggers Agent 4 (Operational & Regulatory Intelligence Agent).
    Investigates regulatory requirements, infrastructure suitability, workforce,
    suppliers, operational expenditures, risk assessment, and launch roadmap.
    """
    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    business_input = _get_business_input(inv)
    agent = OperationalRegulatoryAgent()

    logger.info(f"API: Running Agent 4 on investigation {investigation_id}")
    report, findings = await agent.run_investigation(business_input, investigation_id, db=db)
    
    _GENERATED_OPERATIONAL_REPORTS[investigation_id] = report
    return report


@router.get("", response_model=Dict[str, Any])
@router.get("/status", response_model=Dict[str, Any])
async def get_operational_agent_status(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Returns Agent 4 execution lifecycle status and current task."""
    stmt = select(AgentExecution).where(
        AgentExecution.investigation_id == investigation_id,
        AgentExecution.agent_id == AGENT_OPERATIONAL
    )
    exec_record = db.scalar(stmt)
    if not exec_record:
        raise HTTPException(status_code=404, detail="Agent 4 execution record not found for this investigation")

    has_report = (investigation_id in _GENERATED_OPERATIONAL_REPORTS) or (exec_record.execution_status == "COMPLETED")
    return {
        "investigation_id": investigation_id,
        "agent_id": AGENT_OPERATIONAL,
        "name": "Operational & Regulatory Intelligence Agent",
        "status": exec_record.execution_status,
        "current_task": exec_record.current_task,
        "started_at": exec_record.started_at,
        "completed_at": exec_record.completed_at,
        "has_generated_report": has_report
    }


@router.get("/report", response_model=OperationalFeasibilityReport)
async def get_operational_report(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Returns the complete structured Operational Feasibility Report."""
    if investigation_id in _GENERATED_OPERATIONAL_REPORTS:
        return _GENERATED_OPERATIONAL_REPORTS[investigation_id]

    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    business_input = _get_business_input(inv)
    agent = OperationalRegulatoryAgent()
    report, _ = await agent.run_investigation(business_input, investigation_id, db=db)
    _GENERATED_OPERATIONAL_REPORTS[investigation_id] = report
    return report


@router.get("/findings", response_model=List[Dict[str, Any]])
async def get_operational_findings(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Returns structured findings discovered by Agent 4."""
    stmt = select(AgentFindingModel).where(
        AgentFindingModel.investigation_id == investigation_id,
        AgentFindingModel.agent_id == AGENT_OPERATIONAL
    )
    records = db.scalars(stmt).all()
    return [
        {
            "finding_id": r.id,
            "finding_reference": r.finding_reference,
            "finding_type": r.finding_type,
            "domain": r.domain,
            "title": r.title,
            "description": r.description,
            "evidence": r.evidence,
            "calculations": r.calculations,
            "assumptions": r.assumptions,
            "confidence": r.confidence,
            "risk_category": r.risk_category,
            "suggested_next_action": r.suggested_next_action,
            "created_at": r.created_at
        }
        for r in records
    ]


@router.get("/evidence", response_model=List[Dict[str, Any]])
async def get_operational_evidence(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Returns external intelligence evidence sources collected by Agent 4."""
    stmt = select(EvidenceSource).where(
        EvidenceSource.investigation_id == investigation_id,
        EvidenceSource.agent_id == AGENT_OPERATIONAL
    )
    records = db.scalars(stmt).all()
    return [
        {
            "id": r.id,
            "source_title": r.source_title,
            "source_url": r.source_url,
            "source_domain": r.source_domain,
            "source_type": r.source_type,
            "source_excerpt": r.source_excerpt,
            "retrieved_at": r.retrieved_at
        }
        for r in records
    ]


@router.get("/risks", response_model=List[OperationalRiskItem])
async def get_operational_risks(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Returns operational risk items from report."""
    if investigation_id in _GENERATED_OPERATIONAL_REPORTS:
        return _GENERATED_OPERATIONAL_REPORTS[investigation_id].operational_risks

    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    business_input = _get_business_input(inv)
    agent = OperationalRegulatoryAgent()
    report, _ = await agent.run_investigation(business_input, investigation_id, db=db)
    _GENERATED_OPERATIONAL_REPORTS[investigation_id] = report
    return report.operational_risks


@router.get("/roadmap", response_model=List[LaunchMilestone])
async def get_operational_roadmap(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Returns phased launch roadmap milestones."""
    if investigation_id in _GENERATED_OPERATIONAL_REPORTS:
        return _GENERATED_OPERATIONAL_REPORTS[investigation_id].launch_roadmap

    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    business_input = _get_business_input(inv)
    agent = OperationalRegulatoryAgent()
    report, _ = await agent.run_investigation(business_input, investigation_id, db=db)
    _GENERATED_OPERATIONAL_REPORTS[investigation_id] = report
    return report.launch_roadmap
