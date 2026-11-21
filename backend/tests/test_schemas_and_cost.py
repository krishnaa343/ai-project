import pytest
from shared.schemas import BusinessInput, AgentFinding, FindingType, RiskCategory
from shared.exceptions import ResourceLimitExceededError
from backend.app.services.cost_service import CostTrackerService

def test_business_input_validation():
    valid = BusinessInput(
        idea_name="Test Venture",
        description="A validated test venture description for enterprise BI.",
        target_location="Denver, CO",
        available_investment=50000.0,
        business_category="SaaS"
    )
    assert valid.available_investment == 50000.0
    assert valid.expected_scale == "SMALL"

def test_agent_finding_schema():
    finding = AgentFinding(
        finding_id="f-100",
        investigation_id="inv-200",
        agent_id="agent_1_market_customer",
        finding_type=FindingType.MARKET_OPPORTUNITY,
        domain="Market Sizing",
        description="Identified 12% annual growth in regional B2B demand.",
        confidence=0.88,
        risk_category=RiskCategory.LOW,
        evidence=["Industry report 2026", "Census bureau data"]
    )
    assert finding.confidence == 0.88
    assert len(finding.evidence) == 2

def test_cost_tracker_limits():
    tracker = CostTrackerService()
    # Record normal usage
    record = tracker.record_usage(
        investigation_id="inv-test",
        agent_id="agent_1",
        model="gpt-4o-mini",
        prompt_tokens=1000,
        completion_tokens=500
    )
    assert record.total_calls == 1
    assert record.total_tokens == 1500
    assert record.total_estimated_cost_usd > 0
