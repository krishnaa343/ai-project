import pytest
from agents.market_intelligence.agent import MarketIntelligenceAgent
from agents.market_intelligence.query_builder import MarketQueryBuilder
from agents.market_intelligence.analysis import MarketAnalysisEngine
from shared.schemas import BusinessInput, BusinessScale, AgentFinding


@pytest.fixture
def sample_business_input():
    return BusinessInput(
        idea_name="AI Medical Records Transcriber",
        description="Real-time speech-to-text EHR documentation for outpatient clinics.",
        target_location="Texas, USA",
        available_investment=100000.0,
        business_category="HealthTech",
        expected_scale=BusinessScale.SMALL,
        target_audience="Private clinics and physician groups"
    )


def test_query_builder(sample_business_input):
    queries = MarketQueryBuilder.build_research_queries(sample_business_input, max_queries=4)
    assert len(queries) == 4
    assert any("HealthTech" in q for q in queries)
    assert any("Texas, USA" in q for q in queries)


def test_market_analysis_engine(sample_business_input):
    segments = MarketAnalysisEngine.identify_customer_segments(sample_business_input)
    assert len(segments) >= 2
    assert segments[0].geographic_characteristics == "Texas, USA"

    demand = MarketAnalysisEngine.evaluate_demand(sample_business_input, search_evidence_count=3)
    assert demand.demand_level in ("MODERATE", "STRONG")
    assert len(demand.demand_drivers) > 0

    trends = MarketAnalysisEngine.identify_trends(sample_business_input)
    assert len(trends) >= 2

    geo = MarketAnalysisEngine.analyze_geography(sample_business_input)
    assert geo.target_region == "Texas, USA"


@pytest.mark.asyncio
async def test_agent_1_full_pipeline_mock(sample_business_input):
    agent = MarketIntelligenceAgent()
    report, findings = await agent.run_investigation(sample_business_input, investigation_id="inv-agent1-test")

    assert report.business_name == "AI Medical Records Transcriber"
    assert report.overall_opportunity_score > 0
    assert report.market_sizing.tam.value > 0
    assert report.market_sizing.som.value > 0
    assert len(report.customer_segments) >= 2
    assert len(findings) == 2
    assert findings[0].domain == "Market Opportunity"
    assert findings[0].confidence > 0
