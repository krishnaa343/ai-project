"""
Phase 6 – Agent 3 Financial Feasibility API Integration Tests.
Tests the five API endpoints for Agent 3:
  POST /run, GET status, GET /report, GET /findings, GET /evidence
Uses in-memory SQLite test database (same pattern as Agent 1 & 2 API tests).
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
async def test_agent_3_api_lifecycle(test_db):
    """Full Agent 3 lifecycle: create investigation -> run Agent 3 -> verify status/findings/evidence."""
    inv_payload = {
        "idea_name": "Smart Indoor Farm",
        "description": "Vertical hydroponic farm producing leafy greens for urban restaurants year-round.",
        "target_location": "Denver, CO",
        "available_investment": 200000.0,
        "business_category": "AgriTech & Food",
        "expected_scale": "SMALL",
        "target_audience": "Urban restaurants and grocery chains"
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Create investigation
        create_res = await ac.post("/api/v1/investigations", json=inv_payload)
        assert create_res.status_code == 201
        inv_id = create_res.json()["investigation_id"]

        # 2. Check initial Agent 3 status (PENDING)
        status_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/financial")
        assert status_res.status_code == 200
        status_data = status_res.json()
        assert status_data["status"] == "PENDING"
        assert status_data["agent_id"] == "agent_3_financial_feasibility"

        # 3. Execute Agent 3
        run_res = await ac.post(f"/api/v1/investigations/{inv_id}/agents/financial/run")
        assert run_res.status_code == 200
        report = run_res.json()
        assert report["business_name"] == "Smart Indoor Farm"
        assert report["investigation_id"] == inv_id
        assert "capex" in report
        assert "opex" in report
        assert "revenue_scenarios" in report
        assert "break_even" in report
        assert "returns" in report
        assert "sensitivity_analysis" in report
        assert "monte_carlo" in report
        assert report["overall_financial_viability_verdict"] in ("VIABLE", "CONDITIONAL", "HIGH_RISK", "UNFEASIBLE")

        # 4. Verify completed status
        status_after = await ac.get(f"/api/v1/investigations/{inv_id}/agents/financial")
        assert status_after.status_code == 200
        assert status_after.json()["status"] == "COMPLETED"
        assert status_after.json()["has_generated_report"] is True

        # 5. Retrieve report via GET
        report_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/financial/report")
        assert report_res.status_code == 200
        fetched_report = report_res.json()
        assert fetched_report["business_name"] == "Smart Indoor Farm"
        assert "executive_summary" in fetched_report

        # 6. Retrieve findings
        findings_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/financial/findings")
        assert findings_res.status_code == 200
        findings = findings_res.json()
        assert len(findings) >= 2
        finding_types = [f["finding_type"] for f in findings]
        assert "FINANCIAL_ESTIMATE" in finding_types
        assert "FINANCIAL_RISK" in finding_types

        # 7. Retrieve evidence
        ev_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/financial/evidence")
        assert ev_res.status_code == 200
        evidence_items = ev_res.json()
        assert len(evidence_items) > 0


@pytest.mark.asyncio
async def test_agent_3_capex_opex_values(test_db):
    """Verify CAPEX/OPEX values are consistent with investment amount and business scale."""
    inv_payload = {
        "idea_name": "Boutique Coffee Roastery",
        "description": "Single-origin specialty coffee roasting and direct-to-consumer subscription.",
        "target_location": "Seattle, WA",
        "available_investment": 100000.0,
        "business_category": "Food & Beverage",
        "expected_scale": "SMALL",
        "target_audience": "Coffee enthusiasts"
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        create_res = await ac.post("/api/v1/investigations", json=inv_payload)
        assert create_res.status_code == 201
        inv_id = create_res.json()["investigation_id"]

        run_res = await ac.post(f"/api/v1/investigations/{inv_id}/agents/financial/run")
        assert run_res.status_code == 200
        report = run_res.json()

        # Total CAPEX should be ~60% of investment (60000) + contingency
        capex = report["capex"]
        total_capex = float(capex["total_capex"])
        assert total_capex > 0
        assert total_capex <= 100000.0  # Cannot exceed investment

        # OPEX monthly should be positive
        opex = report["opex"]
        assert float(opex["total_monthly_opex"]) > 0
        assert float(opex["total_annual_opex"]) == float(opex["total_monthly_opex"]) * 12


@pytest.mark.asyncio
async def test_agent_3_not_found_investigation(test_db):
    """Verify 404 for non-existent investigation."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        run_res = await ac.post("/api/v1/investigations/nonexistent-id/agents/financial/run")
        assert run_res.status_code == 404
