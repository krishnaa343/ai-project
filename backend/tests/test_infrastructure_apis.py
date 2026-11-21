import pytest
from httpx import AsyncClient, ASGITransport
from backend.app.main import app


@pytest.mark.asyncio
async def test_ai_status_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.get("/api/v1/ai/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "operational"
    assert "configured_provider" in data
    assert "is_mock" in data
    # Verify no secret leakage
    assert "api_key" not in str(data).lower()


@pytest.mark.asyncio
async def test_research_status_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.get("/api/v1/research/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "operational"
    assert "search_provider" in data
    assert "cache_stats" in data
    assert "api_key" not in str(data).lower()


@pytest.mark.asyncio
async def test_usage_summary_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.get("/api/v1/usage/summary")
    assert res.status_code == 200
    data = res.json()
    assert "total_calls" in data
    assert "total_tokens" in data
    assert "max_calls_limit" in data
    assert data["max_calls_limit"] == 50
