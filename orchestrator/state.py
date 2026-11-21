from typing import Dict, List, Optional, Annotated
from datetime import datetime
from pydantic import BaseModel, Field
import operator

from shared.schemas import BusinessInput, AgentFinding, AgentExecution, AgentStatus
from shared.messages import AgentMessage


class InvestigationState(BaseModel):
    """
    Shared Orchestration State schema for LangGraph.
    Tracks business parameters, agent deliverables, findings accumulator,
    inter-agent communications and composite assessment status.
    """
    investigation_id: str
    business_input: BusinessInput
    
    # Execution records per agent
    agent_executions: Dict[str, AgentExecution] = Field(default_factory=dict)
    
    # Cumulative structured findings from all 4 agents
    findings: List[AgentFinding] = Field(default_factory=list)
    
    # Inter-agent message inbox for cross-checking & conflict resolution
    messages: List[AgentMessage] = Field(default_factory=list)
    
    # Workflow coordination flags
    validation_passed: bool = False
    conflicts_detected: bool = False
    synthesis_ready: bool = False
    is_completed: bool = False
    
    # Final synthesized assessment metadata
    synthesis_summary: Optional[Dict[str, str]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
