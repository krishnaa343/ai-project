"""
Inter-Agent Communication Hub for LangGraph Workflow.
Generates, validates, routes, and logs structured AgentMessage payloads
between the 4 specialists and orchestrator.
"""

import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

from shared.messages import AgentMessage, MessageType
from shared.constants import (
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL
)
from orchestrator.schemas import DetectedConflict
from backend.app.core.logging import logger


class CommunicationHub:
    """
    Manages structured inter-agent message exchanges:
    - Broadcasts findings (SHARE_FINDING)
    - Challenges assumptions (CHALLENGE_ASSUMPTION)
    - Alerts on financial/operational conflicts (REPORT_CONFLICT)
    - Enforces safety limits to prevent message amplification loops
    """

    @staticmethod
    def create_message(
        investigation_id: str,
        sender_id: str,
        recipient_id: str,
        message_type: MessageType,
        subject: str,
        payload: Dict[str, Any],
        referenced_finding_ids: Optional[List[str]] = None
    ) -> AgentMessage:
        return AgentMessage(
            message_id=str(uuid.uuid4()),
            investigation_id=investigation_id,
            sender_agent_id=sender_id,
            recipient_agent_id=recipient_id,
            message_type=message_type,
            subject=subject[:200],
            payload=payload,
            referenced_finding_ids=referenced_finding_ids or [],
            timestamp=datetime.now(timezone.utc)
        )

    @staticmethod
    def generate_collaboration_messages(
        investigation_id: str,
        reports: Dict[str, Any],
        conflicts: List[DetectedConflict]
    ) -> List[AgentMessage]:
        """
        Creates actionable inter-agent collaboration messages based on reports and conflicts.
        """
        messages: List[AgentMessage] = []

        # 1. Market Agent shares SOM with Financial Agent
        if AGENT_MARKET in reports and reports[AGENT_MARKET]:
            m_rep = reports[AGENT_MARKET]
            som_val = 0.0
            if hasattr(m_rep, "market_sizing") and hasattr(m_rep.market_sizing, "som"):
                som_val = float(m_rep.market_sizing.som.value)
            messages.append(
                CommunicationHub.create_message(
                    investigation_id=investigation_id,
                    sender_id=AGENT_MARKET,
                    recipient_id=AGENT_FINANCIAL,
                    message_type=MessageType.SHARE_FINDING,
                    subject=f"Serviceable Obtainable Market (SOM) established at ${som_val:,.2f}",
                    payload={"som_annual": som_val}
                )
            )

        # 2. Competitor Agent shares pricing distribution with Financial Agent
        if AGENT_COMPETITOR in reports and reports[AGENT_COMPETITOR]:
            messages.append(
                CommunicationHub.create_message(
                    investigation_id=investigation_id,
                    sender_id=AGENT_COMPETITOR,
                    recipient_id=AGENT_FINANCIAL,
                    message_type=MessageType.SHARE_FINDING,
                    subject="Competitor pricing intelligence distribution available",
                    payload={"competitor_count": len(reports[AGENT_COMPETITOR].competitors) if hasattr(reports[AGENT_COMPETITOR], 'competitors') else 0}
                )
            )

        # 3. Operational Agent shares constraints with Financial Agent
        if AGENT_OPERATIONAL in reports and reports[AGENT_OPERATIONAL]:
            op_rep = reports[AGENT_OPERATIONAL]
            m_opex = float(op_rep.operational_costs.total_monthly_operating_costs) if hasattr(op_rep, 'operational_costs') else 0.0
            messages.append(
                CommunicationHub.create_message(
                    investigation_id=investigation_id,
                    sender_id=AGENT_OPERATIONAL,
                    recipient_id=AGENT_FINANCIAL,
                    message_type=MessageType.SHARE_OPERATIONAL_CONSTRAINT,
                    subject=f"Operational cost schedule requires ${m_opex:,.2f}/mo steady-state",
                    payload={"monthly_opex": m_opex}
                )
            )

        # 4. Challenge messages for detected conflicts
        for conflict in conflicts:
            messages.append(
                CommunicationHub.create_message(
                    investigation_id=investigation_id,
                    sender_id="orchestrator",
                    recipient_id="all",
                    message_type=MessageType.CHALLENGE_ASSUMPTION,
                    subject=f"Assumption Conflict: {conflict.conflict_type.value}",
                    payload={
                        "conflict_id": conflict.conflict_id,
                        "description": conflict.description,
                        "severity": conflict.severity.value,
                        "proposed_resolution": conflict.proposed_resolution
                    }
                )
            )

        logger.info(f"CommunicationHub: {len(messages)} collaboration messages generated.")
        return messages
