"""
Phase 10: Production Deployment, Health & Readiness Verification Tests
"""

import pytest
from httpx import AsyncClient, ASGITransport
from backend.app.main import app
from backend.app.core.config import settings
from backend.app.database.session import check_database_connection


@pytest.mark.asyncio
async def test_health_endpoint_structure():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["application"] == "NEXUS"
    assert "database_connected" in data
    assert "status" in data


@pytest.mark.asyncio
async def test_readiness_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/v1/ready")
    assert response.status_code in (200, 503)
    data = response.json()
    assert "database_connected" in data


def test_database_connection_checker():
    res = check_database_connection()
    assert isinstance(res, dict)
    assert "configured" in res
    assert "connected" in res
    assert "details" in res
