"""
Phase 8 – LangGraph Multi-Agent Orchestrator Unit and Integration Tests.
Tests state initialization, adapters, conflict detection across the 6 canonical scenarios,
reflection quality evaluation, LangGraph graph construction, and end-to-end execution.
"""

import pytest
from decimal import Decimal
from shared.schemas import BusinessInput, BusinessScale, AgentFinding, FindingType, RiskCategory
from shared.constants import (
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL
)
from orchestrator import (
    nexus_graph,
    build_nexus_graph,
    InvestigationWorkflowState,
    WorkflowStatus,
    FeasibilityVerdict,
    ConflictSeverity,
    ConflictType,
    DetectedConflict,
    ConflictDetectionEngine,
    CommunicationHub,
    ReflectionEngine,
    SynthesisEngine,
    AgentAdapter
)


@pytest.fixture
def sample_business_input():
    return BusinessInput(
        idea_name="OmniClean Autonomous Scrubbers",
        description="Autonomous floor scrubbing robotics for commercial airport terminals and convention centers.",
        target_location="Dallas, Texas",
        available_investment=250000.0,
        business_category="Commercial Robotics",
        expected_scale=BusinessScale.SMALL,
        target_audience="Facility Operations Directors"
    )


class TestAgentAdapters:
    @pytest.mark.asyncio
    async def test_agent_1_adapter_execution(self, sample_business_input):
        res = await AgentAdapter.execute_agent(AGENT_MARKET, sample_business_input, "test-inv-a1", db=None)
        assert res.agent_id == AGENT_MARKET
        assert res.execution_status.value == "COMPLETED"
        assert len(res.findings) >= 2
        assert res.report is not None

    @pytest.mark.asyncio
    async def test_agent_2_adapter_execution(self, sample_business_input):
        res = await AgentAdapter.execute_agent(AGENT_COMPETITOR, sample_business_input, "test-inv-a2", db=None)
        assert res.agent_id == AGENT_COMPETITOR
        assert res.execution_status.value == "COMPLETED"
        assert len(res.findings) >= 2
        assert res.report is not None

    @pytest.mark.asyncio
    async def test_agent_3_adapter_execution(self, sample_business_input):
        res = await AgentAdapter.execute_agent(AGENT_FINANCIAL, sample_business_input, "test-inv-a3", db=None)
        assert res.agent_id == AGENT_FINANCIAL
        assert res.execution_status.value == "COMPLETED"
        assert len(res.findings) >= 2
        assert res.report is not None

    @pytest.mark.asyncio
    async def test_agent_4_adapter_execution(self, sample_business_input):
        res = await AgentAdapter.execute_agent(AGENT_OPERATIONAL, sample_business_input, "test-inv-a4", db=None)
        assert res.agent_id == AGENT_OPERATIONAL
        assert res.execution_status.value == "COMPLETED"
        assert len(res.findings) >= 2
        assert res.report is not None


class TestConflictDetectionEngine:
    def test_market_vs_revenue_conflict_detection(self):
        reports = {
            AGENT_MARKET: {
                "market_sizing": {"som": {"value": 100000.0}}
            },
            AGENT_FINANCIAL: {
                "revenue_scenarios": {"BASE": {"annual_revenue": 300000.0}}
            }
        }
        b_input = {"available_investment": 500000.0}
        conflicts = ConflictDetectionEngine.detect_conflicts(reports, b_input, [])
        assert any(c.conflict_type == ConflictType.MARKET_VS_REVENUE for c in conflicts)

    def test_capex_vs_investment_gap_detection(self):
        reports = {
            AGENT_FINANCIAL: {
                "capex": {"total_capex": 350000.0}
            }
        }
        b_input = {"available_investment": 100000.0}
        conflicts = ConflictDetectionEngine.detect_conflicts(reports, b_input, [])
        assert any(c.conflict_type == ConflictType.CAPEX_VS_INVESTMENT_GAP for c in conflicts)
        c = [x for x in conflicts if x.conflict_type == ConflictType.CAPEX_VS_INVESTMENT_GAP][0]
        assert c.severity == ConflictSeverity.CRITICAL

    def test_missing_operational_costs_detection(self):
        reports = {
            AGENT_OPERATIONAL: {
                "operational_costs": {"total_annual_operating_costs": 200000.0}
            },
            AGENT_FINANCIAL: {
                "opex": {"total_annual_opex": 100000.0}
            }
        }
        b_input = {"available_investment": 500000.0}
        conflicts = ConflictDetectionEngine.detect_conflicts(reports, b_input, [])
        assert any(c.conflict_type == ConflictType.MISSING_OPERATIONAL_COSTS for c in conflicts)


class TestReflectionAndCommunication:
    def test_communication_hub_generation(self):
        reports = {AGENT_MARKET: None, AGENT_COMPETITOR: None}
        conflicts = [
            DetectedConflict(
                conflict_id="c-1",
                conflict_type=ConflictType.CAPEX_VS_INVESTMENT_GAP,
                description="CAPEX exceeds available investment.",
                affected_agents=[AGENT_FINANCIAL],
                severity=ConflictSeverity.CRITICAL
            )
        ]
        msgs = CommunicationHub.generate_collaboration_messages("test-inv-comm", reports, conflicts)
        assert len(msgs) >= 1
        assert any(m.message_type.value == "CHALLENGE_ASSUMPTION" for m in msgs)

    def test_reflection_quality_scoring(self):
        reports = {
            AGENT_MARKET: {},
            AGENT_COMPETITOR: {},
            AGENT_FINANCIAL: {},
            AGENT_OPERATIONAL: {}
        }
        conflicts = []
        eval_res = ReflectionEngine.evaluate(reports, conflicts, iteration=1)
        assert eval_res.quality_score >= 0.75
        assert eval_res.decision == "ACCEPT"


class TestLangGraphExecution:
    @pytest.mark.asyncio
    async def test_full_langgraph_orchestration(self, sample_business_input):
        initial_state = {
            "investigation_id": "test-inv-graph-001",
            "business_input": sample_business_input.model_dump(),
            "workflow_id": "wf-test-001",
            "workflow_status": WorkflowStatus.INITIALIZING.value,
            "current_stage": "starting",
            "agent_executions": {},
            "findings": [],
            "messages": [],
            "reports": {},
            "detected_conflicts": [],
            "resolved_conflicts": [],
            "reflection_attempts": 1,
            "quality_score": 0.85,
            "reflection_decision": "ACCEPT",
            "unresolved_limitations": [],
            "requires_human_review": False,
            "human_review_reason": None,
            "human_review_resolved": False,
            "final_report": None,
            "workflow_errors": []
        }

        config = {"configurable": {"thread_id": "test-thread-001"}}
        final_state = await nexus_graph.ainvoke(initial_state, config=config)

        assert final_state["workflow_status"] == WorkflowStatus.COMPLETED.value
        assert final_state["final_report"] is not None
        report = final_state["final_report"]
        assert report["business_name"] == "OmniClean Autonomous Scrubbers"
        assert report["recommendation"] in (
            FeasibilityVerdict.PROCEED.value,
            FeasibilityVerdict.PROCEED_WITH_CONDITIONS.value
        )
        assert len(final_state["messages"]) >= 2
        assert len(final_state["findings"]) >= 4
