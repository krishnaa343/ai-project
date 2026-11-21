import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy import String, Text, Float, ForeignKey, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.database.base import Base, TimestampMixin


class AgentFindingModel(Base, TimestampMixin):
    """
    Stores structured findings discovered by agents.
    Uses JSON/JSONB for deterministic calculations, evidence lists, and explicit assumptions.
    """
    __tablename__ = "agent_findings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    finding_reference: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    investigation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    agent_execution_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("agent_executions.id", ondelete="SET NULL"), nullable=True, index=True
    )
    agent_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    
    finding_type: Mapped[str] = mapped_column(String(100), nullable=False)
    domain: Mapped[str] = mapped_column(String(150), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Structured collections & calculations (PostgreSQL JSON / JSONB)
    evidence: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    calculations: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    assumptions: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    uncertainty_explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    risk_category: Mapped[str] = mapped_column(String(50), default="MEDIUM", nullable=False)
    suggested_next_action: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    investigation: Mapped["Investigation"] = relationship("Investigation", back_populates="findings")
    agent_execution: Mapped[Optional["AgentExecution"]] = relationship("AgentExecution", back_populates="findings")
    evidence_sources: Mapped[List["EvidenceSource"]] = relationship("EvidenceSource", back_populates="finding")

    __table_args__ = (
        Index("idx_findings_inv_agent", "investigation_id", "agent_id"),
        Index("idx_findings_risk", "risk_category"),
    )
