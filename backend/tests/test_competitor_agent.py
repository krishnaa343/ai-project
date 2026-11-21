import pytest
from agents.competitor_intelligence.agent import CompetitorIntelligenceAgent
from agents.competitor_intelligence.analysis import CompetitorAnalysisEngine
from shared.schemas import BusinessInput, BusinessScale


@pytest.fixture
def sample_venture():
    return BusinessInput(
        idea_name="Automated Compliance Scanner",
        description="Continuous compliance verification for fintech startups.",
        target_location="San Francisco, CA",
        available_investment=120000.0,
        business_category="Cybersecurity & RegTech",
        expected_scale=BusinessScale.SMALL,
        target_audience="Fintech CTOs and CISOs"
    )


def test_competitor_discovery_and_profiling(sample_venture):
    competitors = CompetitorAnalysisEngine.discover_competitors(sample_venture)
    assert len(competitors) >= 3
    assert any(c.competitor_type.value == "DIRECT" for c in competitors)
    assert any(c.competitor_type.value == "SUBSTITUTE" for c in competitors)

    matrix = CompetitorAnalysisEngine.build_comparison_matrix(sample_venture, competitors)
    assert len(matrix.dimensions) > 0
    assert len(matrix.competitor_evaluations) == len(competitors)

    swot = CompetitorAnalysisEngine.generate_swot(sample_venture, competitors)
    assert len(swot.strengths) > 0
    assert len(swot.opportunities) > 0

    gaps = CompetitorAnalysisEngine.identify_market_gaps(sample_venture, competitors)
    assert len(gaps) >= 2


@pytest.mark.asyncio
async def test_agent_2_full_pipeline_mock(sample_venture):
    agent = CompetitorIntelligenceAgent()
    report, findings = await agent.run_investigation(sample_venture, investigation_id="inv-comp-test")

    assert report.business_name == "Automated Compliance Scanner"
    assert len(report.competitors) >= 3
    assert len(report.market_gaps) >= 2
    assert len(findings) == 2
    assert findings[0].domain == "Competitive White Space"
