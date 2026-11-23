"""
Phase 7 – Agent 4 Operational & Regulatory Agent Integration Tests.
Tests jurisdiction classifier, knowledge engine, agent execution pipeline,
findings generation, and report schema validation.
"""

import pytest
from decimal import Decimal
from shared.schemas import BusinessInput, BusinessScale, AgentFinding, FindingType
from agents.operational_regulatory import (
    OperationalRegulatoryAgent,
    OperationalFeasibilityReport,
    FeasibilityVerdict,
    JurisdictionClassifier,
    RequirementStatus,
)


@pytest.fixture
def us_business_input():
    return BusinessInput(
        idea_name="Apex Robotics Depot",
        description="Autonomous mobile robot distribution center and maintenance hub for logistics fleets.",
        target_location="Austin, Texas",
        available_investment=350000.0,
        business_category="Logistics & Robotics",
        expected_scale=BusinessScale.SMALL,
        target_audience="Regional 3PL fulfillment operators"
    )


@pytest.fixture
def india_food_input():
    return BusinessInput(
        idea_name="FreshRoute Microgreens",
        description="Hydroponic urban farm producing organic leafy greens and culinary herbs for premium restaurants.",
        target_location="Bengaluru, Karnataka, India",
        available_investment=120000.0,
        business_category="AgriTech & Food Processing",
        expected_scale=BusinessScale.SMALL,
        target_audience="Fine-dining hospitality chains"
    )


@pytest.fixture
def digital_saas_input():
    return BusinessInput(
        idea_name="CloudAudit AI",
        description="B2B automated compliance and audit platform for financial enterprise clients.",
        target_location="San Francisco, CA",
        available_investment=80000.0,
        business_category="FinTech SaaS",
        expected_scale=BusinessScale.MICRO,
        target_audience="Chief Compliance Officers"
    )


class TestJurisdictionClassifier:
    def test_us_jurisdiction_parsing(self, us_business_input):
        j = JurisdictionClassifier.classify(us_business_input)
        assert j.country == "United States"
        assert j.state_or_province == "Texas"
        assert j.is_physical_operation is True
        assert any("Transport" in r or "Equipment" in r for r in j.regulated_activities)

    def test_india_food_jurisdiction_parsing(self, india_food_input):
        j = JurisdictionClassifier.classify(india_food_input)
        assert j.country == "India"
        assert j.state_or_province == "Karnataka"
        assert j.city_or_municipality == "Bengaluru"
        assert j.is_physical_operation is True
        assert any("Food" in r for r in j.regulated_activities)

    def test_digital_saas_parsing(self, digital_saas_input):
        j = JurisdictionClassifier.classify(digital_saas_input)
        assert j.country == "United States"
        assert j.state_or_province == "California"
        assert j.is_physical_operation is False
        assert any("Data Privacy" in r for r in j.regulated_activities)


class TestOperationalRegulatoryAgent:
    @pytest.mark.asyncio
    async def test_agent_properties(self):
        agent = OperationalRegulatoryAgent()
        assert agent.agent_id == "agent_4_operational_regulatory"
        assert "Operational" in agent.name
        assert "established and operated" in agent.core_question.lower()

    @pytest.mark.asyncio
    async def test_run_investigation_us_business(self, us_business_input):
        agent = OperationalRegulatoryAgent()
        report, findings = await agent.run_investigation(
            business_input=us_business_input,
            investigation_id="test-op-inv-001",
            db=None
        )
        assert isinstance(report, OperationalFeasibilityReport)
        assert report.business_name == "Apex Robotics Depot"
        assert report.overall_verdict in (FeasibilityVerdict.FEASIBLE, FeasibilityVerdict.CONDITIONALLY_FEASIBLE)
        assert len(report.regulatory_compliance) >= 2
        assert report.infrastructure.space_requirement_sqft > 0
        assert report.workforce.total_initial_headcount >= 2
        assert len(report.supply_chain.suppliers) >= 2
        assert len(report.operational_risks) >= 3
        assert len(report.launch_roadmap) >= 5
        assert len(findings) >= 2
        assert any(f.finding_type == FindingType.REGULATORY_REQUIREMENT for f in findings)
        assert any(f.finding_type == FindingType.OPERATIONAL_CONSTRAINT for f in findings)

    @pytest.mark.asyncio
    async def test_run_investigation_india_business(self, india_food_input):
        agent = OperationalRegulatoryAgent()
        report, findings = await agent.run_investigation(
            business_input=india_food_input,
            investigation_id="test-op-inv-002",
            db=None
        )
        assert report.jurisdiction.country == "India"
        req_names = [r.requirement_name for r in report.regulatory_compliance]
        assert any("MCA" in n for n in req_names)
        assert any("GST" in n for n in req_names)
        assert any("Food" in n for n in req_names)
        assert len(findings) >= 2

    @pytest.mark.asyncio
    async def test_execute_method(self, digital_saas_input):
        agent = OperationalRegulatoryAgent()
        findings = await agent.execute(
            business_input=digital_saas_input,
            investigation_id="test-op-inv-003"
        )
        assert len(findings) >= 2
        assert all(isinstance(f, AgentFinding) for f in findings)
