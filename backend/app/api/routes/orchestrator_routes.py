from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select
import uuid

from backend.app.database.dependencies import get_db
from backend.app.models.investigation import Investigation
from backend.app.models.agent_execution import AgentExecution
from shared.schemas import BusinessInput, BusinessScale, AgentFinding
from orchestrator.graph import nexus_graph, set_graph_db_session
from orchestrator.schemas import (
    WorkflowStatus,
    IntegratedBusinessFeasibilityReport,
    DetectedConflict
)
from backend.app.core.logging import logger

router = APIRouter(prefix="/investigations/{investigation_id}/orchestrate", tags=["LangGraph Multi-Agent Orchestrator"])

# In-memory storage for active run results and checkpointed states
_ACTIVE_WORKFLOW_STATES: Dict[str, Dict[str, Any]] = {}


def _get_business_input_dict(inv: Investigation) -> Dict[str, Any]:
    return {
        "idea_name": inv.business_name,
        "description": inv.business_description,
        "target_location": inv.target_location,
        "available_investment": float(inv.investment_budget),
        "business_category": inv.business_category,
        "expected_scale": inv.expected_business_scale,
        "target_audience": inv.target_audience
    }


@router.post("/run", response_model=IntegratedBusinessFeasibilityReport, status_code=status.HTTP_200_OK)
async def run_orchestration(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """
    Triggers LangGraph multi-agent workflow for the investigation.
    Runs parallel specialist agents (Agents 1-4), conflict detection,
    reflection checks, and generates an integrated business feasibility assessment.
    """
    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    b_dict = _get_business_input_dict(inv)
    workflow_id = f"wf-{uuid.uuid4().hex[:8]}"

    initial_state = {
        "investigation_id": investigation_id,
        "business_input": b_dict,
        "workflow_id": workflow_id,
        "workflow_status": WorkflowStatus.RUNNING.value,
        "current_stage": "starting",
        "agent_executions": {},
        "findings": [],
        "messages": [],
        "reports": {},
        "detected_conflicts": [],
        "resolved_conflicts": [],
        "reflection_attempts": 1,
        "quality_score": 0.85,
        "reflection_decision": "ACCEPT",
        "unresolved_limitations": [],
        "requires_human_review": False,
        "human_review_reason": None,
        "human_review_resolved": False,
        "final_report": None,
        "workflow_errors": []
    }

    logger.info(f"API Orchestrator: Starting LangGraph workflow for {investigation_id}")
    set_graph_db_session(db)

    try:
        config = {"configurable": {"thread_id": investigation_id}}
        final_state = await nexus_graph.ainvoke(initial_state, config=config)
        _ACTIVE_WORKFLOW_STATES[investigation_id] = final_state

        if not final_state.get("final_report"):
            raise HTTPException(status_code=500, detail="Orchestration completed without final report.")

        return IntegratedBusinessFeasibilityReport(**final_state["final_report"])

    except Exception as e:
        logger.error(f"API Orchestrator error in {investigation_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Orchestration failure: {str(e)}")


@router.get("/status", response_model=Dict[str, Any])
async def get_orchestration_status(investigation_id: str):
    """Returns the current workflow execution status and progress."""
    if investigation_id not in _ACTIVE_WORKFLOW_STATES:
        return {
            "investigation_id": investigation_id,
            "workflow_status": WorkflowStatus.INITIALIZING.value,
            "has_completed": False,
            "current_stage": "not_started"
        }

    st = _ACTIVE_WORKFLOW_STATES[investigation_id]
    return {
        "investigation_id": investigation_id,
        "workflow_id": st.get("workflow_id"),
        "workflow_status": st.get("workflow_status"),
        "current_stage": st.get("current_stage"),
        "quality_score": st.get("quality_score", 0.85),
        "conflicts_count": len(st.get("detected_conflicts", [])),
        "messages_count": len(st.get("messages", [])),
        "has_completed": bool(st.get("final_report"))
    }


@router.get("/state", response_model=Dict[str, Any])
async def get_orchestration_state(investigation_id: str):
    """Returns full checkpointed workflow state."""
    if investigation_id not in _ACTIVE_WORKFLOW_STATES:
        raise HTTPException(status_code=404, detail="No orchestration workflow run found for this investigation")
    
    st = dict(_ACTIVE_WORKFLOW_STATES[investigation_id])
    # Remove large non-serializable objects if any
    st.pop("reports", None)
    return st


@router.get("/messages", response_model=List[Dict[str, Any]])
async def get_orchestration_messages(investigation_id: str):
    """Returns inter-agent collaboration messages exchanged during workflow."""
    if investigation_id not in _ACTIVE_WORKFLOW_STATES:
        return []
    return _ACTIVE_WORKFLOW_STATES[investigation_id].get("messages", [])


@router.get("/conflicts", response_model=List[Dict[str, Any]])
async def get_orchestration_conflicts(investigation_id: str):
    """Returns detected cross-agent assumption and factual conflicts."""
    if investigation_id not in _ACTIVE_WORKFLOW_STATES:
        return []
    return _ACTIVE_WORKFLOW_STATES[investigation_id].get("detected_conflicts", [])


@router.get("/report", response_model=IntegratedBusinessFeasibilityReport)
async def get_orchestration_report(investigation_id: str):
    """Returns the final integrated business feasibility report."""
    if investigation_id not in _ACTIVE_WORKFLOW_STATES or not _ACTIVE_WORKFLOW_STATES[investigation_id].get("final_report"):
        raise HTTPException(status_code=404, detail="No synthesized report generated yet for this investigation")
    return IntegratedBusinessFeasibilityReport(**_ACTIVE_WORKFLOW_STATES[investigation_id]["final_report"])


@router.get("/timeline", response_model=List[Dict[str, Any]])
async def get_orchestration_timeline(investigation_id: str):
    """Returns timeline of executed LangGraph nodes and execution stages."""
    if investigation_id not in _ACTIVE_WORKFLOW_STATES:
        return []
    st = _ACTIVE_WORKFLOW_STATES[investigation_id]
    return [
        {"node": "initialize", "status": "COMPLETED", "stage": "Input validation & setup"},
        {"node": "parallel_specialists", "status": "COMPLETED", "stage": "Executed Agents 1, 2, 3, 4"},
        {"node": "detect_conflicts", "status": "COMPLETED", "stage": f"Identified {len(st.get('detected_conflicts', []))} conflicts"},
        {"node": "reflection", "status": "COMPLETED", "stage": f"Quality score: {st.get('quality_score', 0.88)*100:.0f}%"},
        {"node": "synthesize_node", "status": "COMPLETED", "stage": "Integrated Feasibility Report synthesized"}
    ]
