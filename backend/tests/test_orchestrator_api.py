"""
Phase 8 – LangGraph Multi-Agent Orchestrator API Integration Tests.
Tests the endpoints:
  POST /api/v1/investigations/{id}/orchestrate/run
  GET /api/v1/investigations/{id}/orchestrate/status
  GET /api/v1/investigations/{id}/orchestrate/state
  GET /api/v1/investigations/{id}/orchestrate/messages
  GET /api/v1/investigations/{id}/orchestrate/conflicts
  GET /api/v1/investigations/{id}/orchestrate/report
  GET /api/v1/investigations/{id}/orchestrate/timeline
"""

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.database.base import Base
from backend.app.database.dependencies import get_db


@pytest.fixture(scope="function")
def test_db():
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    def _override_get_db():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _override_get_db
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


@pytest.mark.asyncio
async def test_orchestration_api_lifecycle(test_db):
    inv_payload = {
        "idea_name": "AgriSense Autonomous Drones",
        "description": "Multi-spectral agricultural survey drones for precision fertilizer and crop monitoring.",
        "target_location": "Des Moines, Iowa",
        "available_investment": 300000.0,
        "business_category": "AgriTech & Robotics",
        "expected_scale": "SMALL",
        "target_audience": "Commercial grain farmers"
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Create investigation
        create_res = await ac.post("/api/v1/investigations", json=inv_payload)
        assert create_res.status_code == 201
        inv_id = create_res.json()["investigation_id"]

        # 2. Check initial status
        init_status = await ac.get(f"/api/v1/investigations/{inv_id}/orchestrate/status")
        assert init_status.status_code == 200
        assert init_status.json()["has_completed"] is False

        # 3. Trigger LangGraph Multi-Agent Orchestration Run
        run_res = await ac.post(f"/api/v1/investigations/{inv_id}/orchestrate/run")
        assert run_res.status_code == 200
        report = run_res.json()
        assert report["business_name"] == "AgriSense Autonomous Drones"
        assert "recommendation" in report
        assert "executive_summary" in report
        assert "market_feasibility_summary" in report
        assert "financial_feasibility_summary" in report
        assert "operational_feasibility_summary" in report
        assert "competitive_feasibility_summary" in report

        # 4. Check completed status
        completed_status = await ac.get(f"/api/v1/investigations/{inv_id}/orchestrate/status")
        assert completed_status.status_code == 200
        assert completed_status.json()["has_completed"] is True
        assert completed_status.json()["workflow_status"] == "COMPLETED"

        # 5. Fetch state
        state_res = await ac.get(f"/api/v1/investigations/{inv_id}/orchestrate/state")
        assert state_res.status_code == 200
        assert state_res.json()["investigation_id"] == inv_id

        # 6. Fetch inter-agent messages
        messages_res = await ac.get(f"/api/v1/investigations/{inv_id}/orchestrate/messages")
        assert messages_res.status_code == 200
        assert len(messages_res.json()) >= 2

        # 7. Fetch conflicts
        conflicts_res = await ac.get(f"/api/v1/investigations/{inv_id}/orchestrate/conflicts")
        assert conflicts_res.status_code == 200

        # 8. Fetch report
        rep_res = await ac.get(f"/api/v1/investigations/{inv_id}/orchestrate/report")
        assert rep_res.status_code == 200
        assert rep_res.json()["business_name"] == "AgriSense Autonomous Drones"

        # 9. Fetch timeline
        timeline_res = await ac.get(f"/api/v1/investigations/{inv_id}/orchestrate/timeline")
        assert timeline_res.status_code == 200
        assert len(timeline_res.json()) >= 4
