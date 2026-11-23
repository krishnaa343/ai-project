"""
LangGraph Multi-Agent Workflow StateGraph for NEXUS.
Coordinates parallel execution of the 4 specialist agents,
inter-agent communication, deterministic conflict detection,
quality reflection, conditional routing, and final synthesis.
"""

import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from langgraph.graph import StateGraph, START, END
from shared.constants import (
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL,
    ALL_AGENTS
)
from shared.schemas import BusinessInput, BusinessScale, AgentStatus
from orchestrator.state import InvestigationWorkflowState
from orchestrator.adapters import AgentAdapter, NormalizedExecutionResult
from orchestrator.conflict_detector import ConflictDetectionEngine
from orchestrator.communication import CommunicationHub
from orchestrator.reflection import ReflectionEngine
from orchestrator.synthesis import SynthesisEngine
from orchestrator.checkpoints import CheckpointManager
from orchestrator.schemas import WorkflowStatus
from backend.app.core.logging import logger


# Global db session holder for graph execution context
_GRAPH_DB_SESSION: Optional[Session] = None


def set_graph_db_session(db: Optional[Session]):
    global _GRAPH_DB_SESSION
    _GRAPH_DB_SESSION = db


# ---------------------------------------------------------------------------
# Graph Nodes
# ---------------------------------------------------------------------------

async def initialize_investigation_node(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Validates inputs, sets up workflow identity, and marks INITIALIZING."""
    logger.info(f"GraphNode: initialize_investigation for {state['investigation_id']}")
    b_input = state["business_input"]
    is_valid = float(b_input.get("available_investment", 0)) > 0

    return {
        "workflow_status": WorkflowStatus.INITIALIZING.value if is_valid else WorkflowStatus.FAILED.value,
        "current_stage": "initialized",
        "workflow_errors": [] if is_valid else ["Available investment must be positive."]
    }


async def execute_agent_1_market(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Executes Agent 1: Market & Customer Intelligence."""
    logger.info(f"GraphNode: execute_agent_1_market for {state['investigation_id']}")
    b_input = BusinessInput(**state["business_input"])
    res = await AgentAdapter.execute_agent(AGENT_MARKET, b_input, state["investigation_id"], db=_GRAPH_DB_SESSION)
    
    findings_dicts = [f.model_dump() for f in res.findings]
    return {
        "agent_executions": {AGENT_MARKET: {"status": res.execution_status.value, "confidence": res.confidence}},
        "reports": {AGENT_MARKET: res.report},
        "findings": findings_dicts
    }


async def execute_agent_2_competitor(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Executes Agent 2: Competitor & Strategic Intelligence."""
    logger.info(f"GraphNode: execute_agent_2_competitor for {state['investigation_id']}")
    b_input = BusinessInput(**state["business_input"])
    res = await AgentAdapter.execute_agent(AGENT_COMPETITOR, b_input, state["investigation_id"], db=_GRAPH_DB_SESSION)
    
    findings_dicts = [f.model_dump() for f in res.findings]
    return {
        "agent_executions": {AGENT_COMPETITOR: {"status": res.execution_status.value, "confidence": res.confidence}},
        "reports": {AGENT_COMPETITOR: res.report},
        "findings": findings_dicts
    }


async def execute_agent_3_financial(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Executes Agent 3: Financial Feasibility & Investment."""
    logger.info(f"GraphNode: execute_agent_3_financial for {state['investigation_id']}")
    b_input = BusinessInput(**state["business_input"])
    res = await AgentAdapter.execute_agent(AGENT_FINANCIAL, b_input, state["investigation_id"], db=_GRAPH_DB_SESSION)
    
    findings_dicts = [f.model_dump() for f in res.findings]
    return {
        "agent_executions": {AGENT_FINANCIAL: {"status": res.execution_status.value, "confidence": res.confidence}},
        "reports": {AGENT_FINANCIAL: res.report},
        "findings": findings_dicts
    }


async def execute_agent_4_operational(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Executes Agent 4: Operational & Regulatory Intelligence."""
    logger.info(f"GraphNode: execute_agent_4_operational for {state['investigation_id']}")
    b_input = BusinessInput(**state["business_input"])
    res = await AgentAdapter.execute_agent(AGENT_OPERATIONAL, b_input, state["investigation_id"], db=_GRAPH_DB_SESSION)
    
    findings_dicts = [f.model_dump() for f in res.findings]
    return {
        "agent_executions": {AGENT_OPERATIONAL: {"status": res.execution_status.value, "confidence": res.confidence}},
        "reports": {AGENT_OPERATIONAL: res.report},
        "findings": findings_dicts
    }


async def detect_conflicts_and_communicate_node(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """
    Examines all completed specialist reports, runs deterministic conflict detection,
    and generates inter-agent collaboration messages.
    """
    logger.info(f"GraphNode: detect_conflicts_and_communicate for {state['investigation_id']}")
    reports = state.get("reports", {})
    conflicts = ConflictDetectionEngine.detect_conflicts(
        reports=reports,
        business_input=state["business_input"],
        findings=state.get("findings", [])
    )

    messages = CommunicationHub.generate_collaboration_messages(
        investigation_id=state["investigation_id"],
        reports=reports,
        conflicts=conflicts
    )

    conflicts_dicts = [c.model_dump() for c in conflicts]
    messages_dicts = [m.model_dump() for m in messages]

    return {
        "detected_conflicts": conflicts_dicts,
        "messages": messages_dicts,
        "current_stage": "conflicts_detected"
    }


async def reflection_node(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Evaluates findings completeness and determines conditional routing."""
    logger.info(f"GraphNode: reflection_node for {state['investigation_id']}")
    reports = state.get("reports", {})
    
    # Reconstitute detected conflicts from dicts
    conflicts = []
    from orchestrator.schemas import DetectedConflict
    for cd in state.get("detected_conflicts", []):
        try:
            conflicts.append(DetectedConflict(**cd))
        except Exception:
            pass

    current_iter = state.get("reflection_attempts", 1)
    eval_res = ReflectionEngine.evaluate(
        reports=reports,
        conflicts=conflicts,
        iteration=current_iter,
        max_iterations=2
    )

    return {
        "reflection_attempts": current_iter + 1,
        "quality_score": eval_res.quality_score,
        "reflection_decision": eval_res.decision,
        "unresolved_limitations": eval_res.unresolved_limitations,
        "current_stage": "reflection_evaluated"
    }


def route_reflection_decision(state: InvestigationWorkflowState) -> str:
    """Conditional routing based on reflection quality check."""
    decision = state.get("reflection_decision", "ACCEPT")
    logger.info(f"Routing conditional edge: decision is {decision}")
    
    # If synthesis is ready or maximum reflections reached -> synthesize
    if decision == "ACCEPT" or state.get("reflection_attempts", 1) >= 2:
        return "synthesize_node"
    elif decision == "REQUEST_REVISION":
        # Re-run Financial Agent with aligned assumptions
        return "refine_financial_node"
    else:
        return "synthesize_node"


async def refine_financial_node(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Refinement pass for Agent 3 incorporating Agent 1/2/4 findings."""
    logger.info(f"GraphNode: refine_financial_node executing refinement pass for {state['investigation_id']}")
    b_input = BusinessInput(**state["business_input"])
    res = await AgentAdapter.execute_agent(AGENT_FINANCIAL, b_input, state["investigation_id"], db=_GRAPH_DB_SESSION)
    
    return {
        "reports": {AGENT_FINANCIAL: res.report},
        "current_stage": "financial_refined"
    }


async def synthesize_node(state: InvestigationWorkflowState) -> Dict[str, Any]:
    """Synthesizes final integrated feasibility report across all 4 specialist reports."""
    logger.info(f"GraphNode: synthesize_node for {state['investigation_id']}")
    reports = state.get("reports", {})

    from orchestrator.schemas import DetectedConflict, ReflectionEvaluation
    conflicts = [DetectedConflict(**c) for c in state.get("detected_conflicts", [])]
    
    final_report = SynthesisEngine.synthesize(
        investigation_id=state["investigation_id"],
        business_input=state["business_input"],
        reports=reports,
        conflicts=conflicts
    )

    return {
        "final_report": final_report.model_dump(),
        "workflow_status": WorkflowStatus.COMPLETED.value,
        "current_stage": "synthesis_complete"
    }


# ---------------------------------------------------------------------------
# Graph Construction & Compilation
# ---------------------------------------------------------------------------

def build_nexus_graph() -> StateGraph:
    """Constructs the LangGraph StateGraph with parallel specialist execution."""
    workflow = StateGraph(InvestigationWorkflowState)

    # 1. Add nodes
    workflow.add_node("initialize", initialize_investigation_node)
    workflow.add_node("agent_1_market", execute_agent_1_market)
    workflow.add_node("agent_2_competitor", execute_agent_2_competitor)
    workflow.add_node("agent_3_financial", execute_agent_3_financial)
    workflow.add_node("agent_4_operational", execute_agent_4_operational)
    workflow.add_node("detect_conflicts", detect_conflicts_and_communicate_node)
    workflow.add_node("reflection", reflection_node)
    workflow.add_node("refine_financial_node", refine_financial_node)
    workflow.add_node("synthesize_node", synthesize_node)

    # 2. Add edges: Fan-out from initialize to 4 specialist agents in parallel
    workflow.add_edge(START, "initialize")
    workflow.add_edge("initialize", "agent_1_market")
    workflow.add_edge("initialize", "agent_2_competitor")
    workflow.add_edge("initialize", "agent_3_financial")
    workflow.add_edge("initialize", "agent_4_operational")

    # 3. Fan-in from all 4 specialist agents into conflict detection
    workflow.add_edge("agent_1_market", "detect_conflicts")
    workflow.add_edge("agent_2_competitor", "detect_conflicts")
    workflow.add_edge("agent_3_financial", "detect_conflicts")
    workflow.add_edge("agent_4_operational", "detect_conflicts")

    # 4. Conflict detection leads into reflection quality evaluation
    workflow.add_edge("detect_conflicts", "reflection")

    # 5. Conditional routing based on reflection decision
    workflow.add_conditional_edges(
        "reflection",
        route_reflection_decision,
        {
            "synthesize_node": "synthesize_node",
            "refine_financial_node": "refine_financial_node"
        }
    )

    # 6. Refinement loops directly into final synthesis
    workflow.add_edge("refine_financial_node", "synthesize_node")

    # 7. Final synthesis to END
    workflow.add_edge("synthesize_node", END)

    return workflow


# Compiled singleton graph
nexus_graph = build_nexus_graph().compile(checkpointer=CheckpointManager.get_checkpointer())
