"""
Phase 6 – Agent 3 Financial Feasibility Agent Integration Tests.
Tests assumptions builder, agent execution pipeline, report structure,
and finding persistence.
"""

import pytest
from decimal import Decimal

from shared.schemas import BusinessInput, BusinessScale, AgentFinding, FindingType
from agents.financial_feasibility.financial_assumptions import FinancialAssumptionsBuilder
from agents.financial_feasibility.agent import FinancialFeasibilityAgent
from agents.financial_feasibility.schemas import FinancialFeasibilityReport


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_business_input():
    return BusinessInput(
        idea_name="Urban Smart Gym",
        description="A tech-enabled fitness studio offering personalized AI coaching for urban professionals.",
        target_location="Austin, TX",
        available_investment=150000.0,
        business_category="Fitness & Wellness",
        expected_scale=BusinessScale.SMALL,
        target_audience="Health-conscious urban professionals aged 25-45"
    )


@pytest.fixture
def micro_business_input():
    return BusinessInput(
        idea_name="Home Bakery Subscription",
        description="Artisan sourdough bread subscription delivered weekly to local residents.",
        target_location="Portland, OR",
        available_investment=25000.0,
        business_category="Food & Beverage",
        expected_scale=BusinessScale.MICRO,
        target_audience="Local food enthusiasts"
    )


@pytest.fixture
def mock_agent1_findings():
    return [
        AgentFinding(
            finding_id="a1-f1",
            investigation_id="test-inv-1",
            agent_id="agent_1_market_customer",
            finding_type=FindingType.MARKET_OPPORTUNITY,
            domain="Market Sizing",
            description="SOM estimated at $864,000 annual revenue opportunity.",
            calculation={"tam": 50000000, "sam": 5000000, "som": 864000},
            confidence=0.85,
        )
    ]


@pytest.fixture
def mock_agent2_findings():
    return [
        AgentFinding(
            finding_id="a2-f1",
            investigation_id="test-inv-1",
            agent_id="agent_2_competitor_strategic",
            finding_type=FindingType.COMPETITOR_STRENGTH,
            domain="Competitor Pricing",
            description="Market P50 competitor pricing identified at $1800 per customer/year.",
            calculation={"p50": 1800, "p25": 1200, "p75": 2500},
            confidence=0.80,
        )
    ]


# ---------------------------------------------------------------------------
# FinancialAssumptionsBuilder Tests
# ---------------------------------------------------------------------------

class TestFinancialAssumptionsBuilder:
    def test_build_assumptions_defaults(self, sample_business_input):
        params, assumptions = FinancialAssumptionsBuilder.build_assumptions(
            business_input=sample_business_input
        )
        assert "equipment" in params
        assert "fitout" in params
        assert "selling_price" in params
        assert "monthly_volume" in params
        assert isinstance(params["selling_price"], Decimal)
        assert isinstance(params["monthly_volume"], int)
        assert len(assumptions) >= 4

    def test_assumptions_with_agent1_integration(self, sample_business_input, mock_agent1_findings):
        params, assumptions = FinancialAssumptionsBuilder.build_assumptions(
            business_input=sample_business_input,
            agent_1_findings=mock_agent1_findings
        )
        # With SOM of 864000 and default selling price of 2400:
        # annual_units = 864000 / 2400 = 360, monthly = 30
        assert params["monthly_volume"] >= 5
        # Check that at least one assumption references AGENT_1_MARKET
        origins = [a.origin for a in assumptions]
        assert "AGENT_1_MARKET" in origins or "BENCHMARK_MODEL" in origins

    def test_assumptions_with_agent2_pricing(self, sample_business_input, mock_agent2_findings):
        params, assumptions = FinancialAssumptionsBuilder.build_assumptions(
            business_input=sample_business_input,
            agent_2_findings=mock_agent2_findings
        )
        # Agent 2 p50 pricing should override benchmark
        assert params["selling_price"] == Decimal("1800")
        price_assumption = [a for a in assumptions if a.name == "Unit Selling Price"][0]
        assert price_assumption.origin == "AGENT_2_COMPETITOR"

    def test_assumptions_with_both_upstream_agents(
        self, sample_business_input, mock_agent1_findings, mock_agent2_findings
    ):
        params, assumptions = FinancialAssumptionsBuilder.build_assumptions(
            business_input=sample_business_input,
            agent_1_findings=mock_agent1_findings,
            agent_2_findings=mock_agent2_findings
        )
        # With p50 selling price $1800 and SOM $864,000:
        # annual_units = 864000 / 1800 = 480, monthly = 40
        assert params["selling_price"] == Decimal("1800")
        assert params["monthly_volume"] == 40

    def test_micro_scale_adjusts_opex(self, micro_business_input):
        params, assumptions = FinancialAssumptionsBuilder.build_assumptions(
            business_input=micro_business_input
        )
        assert params["monthly_rent"] == Decimal("1000.00")
        assert params["monthly_payroll"] == Decimal("3000.00")

    def test_capex_allocation_percentages(self, sample_business_input):
        params, _ = FinancialAssumptionsBuilder.build_assumptions(
            business_input=sample_business_input
        )
        budget = Decimal(str(sample_business_input.available_investment))
        allocated = budget * Decimal("0.60")
        assert params["equipment"] == (allocated * Decimal("0.45")).quantize(Decimal("0.01"))
        assert params["fitout"] == (allocated * Decimal("0.30")).quantize(Decimal("0.01"))
        assert params["licenses"] == (allocated * Decimal("0.15")).quantize(Decimal("0.01"))


# ---------------------------------------------------------------------------
# FinancialFeasibilityAgent Integration Tests (no DB, mock providers)
# ---------------------------------------------------------------------------

class TestFinancialFeasibilityAgent:
    @pytest.mark.asyncio
    async def test_run_investigation_returns_report_and_findings(self, sample_business_input):
        agent = FinancialFeasibilityAgent()
        report, findings = await agent.run_investigation(
            business_input=sample_business_input,
            investigation_id="test-fin-inv-001",
            db=None
        )
        assert isinstance(report, FinancialFeasibilityReport)
        assert report.business_name == "Urban Smart Gym"
        assert report.investigation_id == "test-fin-inv-001"
        assert len(findings) >= 2

    @pytest.mark.asyncio
    async def test_report_contains_all_sections(self, sample_business_input):
        agent = FinancialFeasibilityAgent()
        report, _ = await agent.run_investigation(
            business_input=sample_business_input,
            investigation_id="test-fin-inv-002",
            db=None
        )
        assert report.capex is not None
        assert report.opex is not None
        assert report.revenue_scenarios is not None
        assert "BASE" in report.revenue_scenarios
        assert report.break_even is not None
        assert report.returns is not None
        assert report.sensitivity_analysis is not None
        assert report.monte_carlo is not None
        assert len(report.assumptions_register) >= 4
        assert report.executive_summary is not None
        assert report.overall_financial_viability_verdict in ("VIABLE", "CONDITIONAL", "HIGH_RISK", "UNFEASIBLE")

    @pytest.mark.asyncio
    async def test_agent_id_and_properties(self, sample_business_input):
        agent = FinancialFeasibilityAgent()
        assert agent.agent_id == "agent_3_financial_feasibility"
        assert "Financial" in agent.name
        assert "returns" in agent.core_question.lower()

    @pytest.mark.asyncio
    async def test_execute_returns_findings(self, sample_business_input):
        agent = FinancialFeasibilityAgent()
        findings = await agent.execute(
            business_input=sample_business_input,
            investigation_id="test-fin-inv-003",
            db=None
        )
        assert len(findings) >= 2
        assert all(isinstance(f, AgentFinding) for f in findings)
        finding_types = [f.finding_type for f in findings]
        assert FindingType.FINANCIAL_ESTIMATE in finding_types
        assert FindingType.FINANCIAL_RISK in finding_types

    @pytest.mark.asyncio
    async def test_micro_scale_investigation(self, micro_business_input):
        agent = FinancialFeasibilityAgent()
        report, findings = await agent.run_investigation(
            business_input=micro_business_input,
            investigation_id="test-fin-inv-004",
            db=None
        )
        assert report.capex.total_capex > Decimal("0")
        assert report.opex.total_monthly_opex > Decimal("0")
        assert len(findings) >= 2
