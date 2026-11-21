import uuid
from typing import Optional, Dict, Any
from sqlalchemy import String, Text, ForeignKey, Index
from sqlalchemy.types import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.database.base import Base, TimestampMixin


class AgentMessageModel(Base, TimestampMixin):
    """Stores inter-agent communicative messages and coordination signals."""
    __tablename__ = "agent_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    investigation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sender_agent_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    recipient_agent_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # None = broadcast/orchestrator
    
    message_type: Mapped[str] = mapped_column(String(100), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    message_content: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    related_finding_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    message_status: Mapped[str] = mapped_column(String(50), default="DELIVERED", nullable=False)

    # Relationships
    investigation: Mapped["Investigation"] = relationship("Investigation", back_populates="agent_messages")

    __table_args__ = (
        Index("idx_agent_msgs_inv_recipient", "investigation_id", "recipient_agent_id"),
    )
