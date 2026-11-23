"""
Comprehensive TypedDict InvestigationState schema for LangGraph.
Includes reducers for parallel agent executions, finding aggregation,
inter-agent messages, conflict tracking, and reflection state.
"""

from typing import Dict, List, Optional, Any, Annotated
from typing_extensions import TypedDict

def merge_dicts(a: Dict[str, Any], b: Dict[str, Any]) -> Dict[str, Any]:
    """Reducer that merges two dictionaries without mutating the inputs."""
    res = dict(a or {})
    res.update(b or {})
    return res


def append_list(a: List[Any], b: List[Any]) -> List[Any]:
    """Reducer that combines two lists preserving elements."""
    if not a:
        return list(b or [])
    if not b:
        return list(a)
    return list(a) + list(b)


class InvestigationWorkflowState(TypedDict):
    """
    Comprehensive Typed Investigation State for LangGraph StateGraph.
    Uses operator.add / append_list reducers so parallel node outputs safely merge.
    """
    # Investigation identity
    investigation_id: str
    business_input: Dict[str, Any]
    workflow_id: str
    workflow_status: str
    current_stage: str

    # Agent executions (Agent ID -> AgentExecution dict)
    agent_executions: Annotated[Dict[str, Any], merge_dicts]

    # Cumulative findings from all agents
    findings: Annotated[List[Dict[str, Any]], append_list]

    # Inter-agent communication messages
    messages: Annotated[List[Dict[str, Any]], append_list]

    # Specialist reports stored by agent_id
    reports: Annotated[Dict[str, Any], merge_dicts]

    # Conflict detection state
    detected_conflicts: Annotated[List[Dict[str, Any]], append_list]
    resolved_conflicts: Annotated[List[Dict[str, Any]], append_list]

    # Reflection & quality state
    reflection_attempts: int
    quality_score: float
    reflection_decision: str
    unresolved_limitations: Annotated[List[str], append_list]

    # Human-in-the-loop review state
    requires_human_review: bool
    human_review_reason: Optional[str]
    human_review_resolved: bool

    # Final integrated report synthesis
    final_report: Optional[Dict[str, Any]]
    workflow_errors: Annotated[List[str], append_list]
