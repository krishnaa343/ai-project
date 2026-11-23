"""
Phase 7 – Agent 4 Operational & Regulatory API Integration Tests.
Tests the endpoints:
  POST /run
  GET status
  GET /report
  GET /findings
  GET /evidence
  GET /risks
  GET /roadmap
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
async def test_agent_4_api_lifecycle(test_db):
    inv_payload = {
        "idea_name": "Urban Cold Storage Hub",
        "description": "Temperature-controlled micro-warehousing for perishable food deliveries.",
        "target_location": "Chicago, IL",
        "available_investment": 250000.0,
        "business_category": "Logistics & Cold Storage",
        "expected_scale": "SMALL",
        "target_audience": "Grocery e-commerce platforms"
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Create investigation
        create_res = await ac.post("/api/v1/investigations", json=inv_payload)
        assert create_res.status_code == 201
        inv_id = create_res.json()["investigation_id"]

        # 2. Check initial status
        status_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/operational")
        assert status_res.status_code == 200
        assert status_res.json()["status"] == "PENDING"
        assert status_res.json()["agent_id"] == "agent_4_operational_regulatory"

        # 3. Trigger execution
        run_res = await ac.post(f"/api/v1/investigations/{inv_id}/agents/operational/run")
        assert run_res.status_code == 200
        report = run_res.json()
        assert report["business_name"] == "Urban Cold Storage Hub"
        assert "overall_verdict" in report
        assert "regulatory_compliance" in report
        assert "infrastructure" in report
        assert "workforce" in report
        assert "supply_chain" in report
        assert "operational_costs" in report
        assert "operational_risks" in report
        assert "launch_roadmap" in report

        # 4. Check completed status
        status_after = await ac.get(f"/api/v1/investigations/{inv_id}/agents/operational/status")
        assert status_after.status_code == 200
        assert status_after.json()["status"] == "COMPLETED"
        assert status_after.json()["has_generated_report"] is True

        # 5. Fetch report via GET
        report_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/operational/report")
        assert report_res.status_code == 200
        assert report_res.json()["business_name"] == "Urban Cold Storage Hub"

        # 6. Fetch findings
        findings_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/operational/findings")
        assert findings_res.status_code == 200
        findings = findings_res.json()
        assert len(findings) >= 2

        # 7. Fetch evidence
        ev_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/operational/evidence")
        assert ev_res.status_code == 200
        assert len(ev_res.json()) > 0

        # 8. Fetch risks
        risks_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/operational/risks")
        assert risks_res.status_code == 200
        assert len(risks_res.json()) >= 3

        # 9. Fetch roadmap
        roadmap_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/operational/roadmap")
        assert roadmap_res.status_code == 200
        assert len(roadmap_res.json()) >= 5
