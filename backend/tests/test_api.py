import pytest
from httpx import AsyncClient, ASGITransport
from backend.app.main import app

@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["application"] == "NEXUS"
    assert data["llm_provider"] == "mock"
    assert data["database_configured"] is False

@pytest.mark.asyncio
async def test_agents_registry_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/v1/agents")
    assert response.status_code == 200
    agents = response.json()
    assert len(agents) == 4
    agent_ids = [a["agent_id"] for a in agents]
    assert "agent_1_market_customer" in agent_ids
    assert "agent_2_competitor_strategic" in agent_ids
    assert "agent_3_financial_feasibility" in agent_ids
    assert "agent_4_operational_regulatory" in agent_ids

@pytest.mark.asyncio
async def test_create_investigation_endpoint():
    payload = {
        "idea_name": "AI Solar Grid Optimizer",
        "description": "Smart software for distributed energy grid optimization.",
        "target_location": "California, USA",
        "available_investment": 75000.0,
        "business_category": "CleanTech",
        "expected_scale": "SMALL",
        "target_audience": "Solar farm operators"
    }
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/investigations", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "investigation_id" in data
    assert data["business_input"]["idea_name"] == "AI Solar Grid Optimizer"
    assert data["status"] == "PENDING_DISPATCH"
    assert len(data["agents_assigned"]) == 4
