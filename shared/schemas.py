"""
NEXUS Shared Schemas & Domain Contracts.

These schemas define the universal data contracts across:
- The four specialized intelligence agents (Agents 1-4)
- The LangGraph orchestrator
- The FastAPI persistence & reporting layers
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


class AgentStatus(str, Enum):
    """Execution status states for agents and workflows."""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    PARTIALLY_COMPLETED = "PARTIALLY_COMPLETED"
    FAILED = "FAILED"


class RiskCategory(str, Enum):
    """Standardized risk categories across business intelligence domains."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class FindingType(str, Enum):
    """Categorization of agent findings."""
    MARKET_OPPORTUNITY = "MARKET_OPPORTUNITY"
    CUSTOMER_NEED = "CUSTOMER_NEED"
    COMPETITOR_STRENGTH = "COMPETITOR_STRENGTH"
    COMPETITOR_WEAKNESS = "COMPETITOR_WEAKNESS"
    MARKET_GAP = "MARKET_GAP"
    FINANCIAL_ESTIMATE = "FINANCIAL_ESTIMATE"
    FINANCIAL_RISK = "FINANCIAL_RISK"
    OPERATIONAL_CONSTRAINT = "OPERATIONAL_CONSTRAINT"
    REGULATORY_REQUIREMENT = "REGULATORY_REQUIREMENT"
    GENERAL_OBSERVATION = "GENERAL_OBSERVATION"


class BusinessScale(str, Enum):
    """Target scale of the proposed business."""
    MICRO = "MICRO"
    SMALL = "SMALL"
    MEDIUM = "MEDIUM"
    LARGE = "LARGE"
    ENTERPRISE = "ENTERPRISE"


class BusinessInput(BaseModel):
    """User input describing the proposed business venture."""
    model_config = ConfigDict(frozen=True)

    idea_name: str = Field(..., min_length=2, max_length=150, description="Title of the venture")
    description: str = Field(..., min_length=10, max_length=2000, description="Detailed concept description")
    target_location: str = Field(..., min_length=2, max_length=100, description="City, country or operating region")
    available_investment: float = Field(..., gt=0, description="Available initial capital in USD")
    business_category: str = Field(..., min_length=2, max_length=100, description="Industry or business sector")
    expected_scale: BusinessScale = Field(default=BusinessScale.SMALL, description="Planned operational scale")
    target_audience: Optional[str] = Field(None, max_length=500, description="Anticipated customer segment")


class AgentFinding(BaseModel):
    """
    Standardized finding contract produced by any of the four specialist agents.
    Enforces evidence-based reporting and explicit assumption tracking.
    """
    finding_id: str = Field(..., description="Unique UUID for this finding")
    investigation_id: str = Field(..., description="Parent investigation ID")
    agent_id: str = Field(..., description="Originating agent (e.g. 'agent_1_market', 'agent_2_competitor')")
    finding_type: FindingType = Field(..., description="Taxonomy of the finding")
    domain: str = Field(..., description="Domain area (e.g. 'Market Sizing', 'Unit Economics')")
    description: str = Field(..., description="Clear factual summary of the finding")
    evidence: List[str] = Field(default_factory=list, description="Citations, sources, data points, or web links")
    calculation: Optional[Dict[str, Any]] = Field(None, description="Deterministic formulas, numbers, or inputs used")
    assumptions: List[str] = Field(default_factory=list, description="Explicit assumptions made during deduction")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score from 0.0 to 1.0")
    uncertainty: Optional[str] = Field(None, description="Explanation of uncertainty factors or missing data")
    risk_category: RiskCategory = Field(default=RiskCategory.MEDIUM, description="Associated risk classification")
    suggested_next_action: Optional[str] = Field(None, description="Recommended strategic step or follow-up")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Timestamp in UTC")


class AgentExecution(BaseModel):
    """Execution tracking record for an individual agent run within an investigation."""
    investigation_id: str = Field(..., description="UUID of the parent investigation")
    agent_id: str = Field(..., description="Identifier of the executing agent")
    execution_status: AgentStatus = Field(default=AgentStatus.PENDING)
    started_at: Optional[datetime] = Field(None, description="UTC start time")
    completed_at: Optional[datetime] = Field(None, description="UTC completion time")
    error_message: Optional[str] = Field(None, description="Error detail if failed")
    usage_metadata: Dict[str, Any] = Field(default_factory=dict, description="Token and resource metrics")
