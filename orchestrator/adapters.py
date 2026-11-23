"""
Normalized Adapter Layer for all 4 Specialist Agents.
Provides uniform execution interface (prepare_input, execute, normalize_result)
without altering the underlying agent implementations.
"""

from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session

from shared.schemas import BusinessInput, AgentFinding, AgentExecution, AgentStatus
from shared.messages import AgentMessage, MessageType
from shared.constants import (
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL
)
from backend.app.core.logging import logger

# Import the actual implemented agents
from agents.market_intelligence import MarketIntelligenceAgent, MarketOpportunityReport
from agents.competitor_intelligence import CompetitorIntelligenceAgent, CompetitiveIntelligenceReport
from agents.financial_feasibility import FinancialFeasibilityAgent, FinancialFeasibilityReport
from agents.operational_regulatory import OperationalRegulatoryAgent, OperationalFeasibilityReport


class NormalizedExecutionResult:
    def __init__(
        self,
        agent_id: str,
        agent_name: str,
        execution_status: AgentStatus,
        report: Optional[Any] = None,
        findings: Optional[List[AgentFinding]] = None,
        evidence: Optional[List[Dict[str, Any]]] = None,
        messages: Optional[List[AgentMessage]] = None,
        errors: Optional[List[str]] = None,
        confidence: float = 0.85,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.execution_status = execution_status
        self.report = report
        self.findings = findings or []
        self.evidence = evidence or []
        self.messages = messages or []
        self.errors = errors or []
        self.confidence = confidence
        self.metadata = metadata or {}


class AgentAdapter:
    """Universal adapter wrapping all 4 specialized agents."""

    @staticmethod
    async def execute_agent(
        agent_id: str,
        business_input: BusinessInput,
        investigation_id: str,
        db: Optional[Session] = None
    ) -> NormalizedExecutionResult:
        logger.info(f"Adapter: Executing specialist {agent_id} for investigation {investigation_id}")
        try:
            if agent_id == AGENT_MARKET:
                agent = MarketIntelligenceAgent()
                report, findings = await agent.run_investigation(business_input, investigation_id, db=db)
                return NormalizedExecutionResult(
                    agent_id=agent.agent_id,
                    agent_name=agent.name,
                    execution_status=AgentStatus.COMPLETED,
                    report=report,
                    findings=findings,
                    evidence=[],
                    confidence=report.overall_opportunity_score if hasattr(report, 'overall_opportunity_score') else 0.85
                )

            elif agent_id == AGENT_COMPETITOR:
                agent = CompetitorIntelligenceAgent()
                report, findings = await agent.run_investigation(business_input, investigation_id, db=db)
                return NormalizedExecutionResult(
                    agent_id=agent.agent_id,
                    agent_name=agent.name,
                    execution_status=AgentStatus.COMPLETED,
                    report=report,
                    findings=findings,
                    evidence=[],
                    confidence=0.85
                )

            elif agent_id == AGENT_FINANCIAL:
                agent = FinancialFeasibilityAgent()
                report, findings = await agent.run_investigation(business_input, investigation_id, db=db)
                return NormalizedExecutionResult(
                    agent_id=agent.agent_id,
                    agent_name=agent.name,
                    execution_status=AgentStatus.COMPLETED,
                    report=report,
                    findings=findings,
                    evidence=report.evidence_register if hasattr(report, 'evidence_register') else [],
                    confidence=0.88
                )

            elif agent_id == AGENT_OPERATIONAL:
                agent = OperationalRegulatoryAgent()
                report, findings = await agent.run_investigation(business_input, investigation_id, db=db)
                return NormalizedExecutionResult(
                    agent_id=agent.agent_id,
                    agent_name=agent.name,
                    execution_status=AgentStatus.COMPLETED,
                    report=report,
                    findings=findings,
                    evidence=report.evidence_register if hasattr(report, 'evidence_register') else [],
                    confidence=report.confidence_score if hasattr(report, 'confidence_score') else 0.88
                )

            else:
                raise ValueError(f"Unknown agent identifier: {agent_id}")

        except Exception as e:
            logger.error(f"Adapter: Execution failure in {agent_id}: {str(e)}", exc_info=True)
            return NormalizedExecutionResult(
                agent_id=agent_id,
                agent_name=agent_id,
                execution_status=AgentStatus.FAILED,
                errors=[str(e)],
                confidence=0.0
            )
