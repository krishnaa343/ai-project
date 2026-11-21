"""
Inter-agent structured message schemas for LangGraph collaboration and conflict resolution.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class MessageType(str, Enum):
    """Categorization of inter-agent communicative acts."""
    SHARE_FINDING = "SHARE_FINDING"
    REQUEST_RESEARCH = "REQUEST_RESEARCH"
    REPORT_CONFLICT = "REPORT_CONFLICT"
    CHALLENGE_ASSUMPTION = "CHALLENGE_ASSUMPTION"
    SHARE_FINANCIAL_ASSUMPTION = "SHARE_FINANCIAL_ASSUMPTION"
    SHARE_MARKET_EVIDENCE = "SHARE_MARKET_EVIDENCE"
    SHARE_OPERATIONAL_CONSTRAINT = "SHARE_OPERATIONAL_CONSTRAINT"
    ACKNOWLEDGE = "ACKNOWLEDGE"


class AgentMessage(BaseModel):
    """Standardized communicative message payload between agents or orchestrator."""
    message_id: str = Field(..., description="Unique message UUID")
    investigation_id: str = Field(..., description="Parent investigation UUID")
    sender_agent_id: str = Field(..., description="Agent sending this message")
    recipient_agent_id: str = Field(..., description="Target agent or 'orchestrator' or 'all'")
    message_type: MessageType = Field(..., description="Intent of message")
    subject: str = Field(..., max_length=200, description="Short summary")
    payload: Dict[str, Any] = Field(default_factory=dict, description="Structured data payload")
    referenced_finding_ids: List[str] = Field(default_factory=list, description="Findings related to this message")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
