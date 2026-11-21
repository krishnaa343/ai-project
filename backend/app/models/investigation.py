import uuid
from typing import Optional, List
from decimal import Decimal
from sqlalchemy import String, Text, Numeric, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.database.base import Base, TimestampMixin


class Investigation(Base, TimestampMixin):
    """
    Core business feasibility investigation record.
    Stores user input parameters, business concept, financial budget and overall status.
    """
    __tablename__ = "investigations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    investigation_reference: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Business Opportunity Inputs
    business_name: Mapped[str] = mapped_column(String(255), nullable=False)
    business_description: Mapped[str] = mapped_column(Text, nullable=False)
    target_location: Mapped[str] = mapped_column(String(255), nullable=False)
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    business_category: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Exact Numeric representation for financial capital (avoids float inaccuracies)
    investment_budget: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    investment_currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    
    expected_business_scale: Mapped[str] = mapped_column(String(50), default="SMALL", nullable=False)
    additional_information: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    target_audience: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Overall Workflow Status
    investigation_status: Mapped[str] = mapped_column(String(50), default="PENDING_DISPATCH", index=True, nullable=False)

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", back_populates="investigations")
    agent_executions: Mapped[List["AgentExecution"]] = relationship(
        "AgentExecution", back_populates="investigation", cascade="all, delete-orphan"
    )
    findings: Mapped[List["AgentFindingModel"]] = relationship(
        "AgentFindingModel", back_populates="investigation", cascade="all, delete-orphan"
    )
    agent_messages: Mapped[List["AgentMessageModel"]] = relationship(
        "AgentMessageModel", back_populates="investigation", cascade="all, delete-orphan"
    )
    evidence_sources: Mapped[List["EvidenceSource"]] = relationship(
        "EvidenceSource", back_populates="investigation", cascade="all, delete-orphan"
    )
    llm_usage_records: Mapped[List["LLMUsageRecord"]] = relationship(
        "LLMUsageRecord", back_populates="investigation", cascade="all, delete-orphan"
    )
    generated_reports: Mapped[List["GeneratedReport"]] = relationship(
        "GeneratedReport", back_populates="investigation", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_investigation_status_created", "investigation_status", "created_at"),
    )
