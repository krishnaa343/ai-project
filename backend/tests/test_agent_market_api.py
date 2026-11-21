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
async def test_agent_1_api_lifecycle(test_db):
    # 1. Create an investigation first
    inv_payload = {
        "idea_name": "Autonomous Warehouse Forklift",
        "description": "Lidar-guided autonomous pallet transport for 3PL facilities.",
        "target_location": "Midwest, USA",
        "available_investment": 250000.0,
        "business_category": "Logistics & Robotics",
        "expected_scale": "SMALL",
        "target_audience": "Distribution center managers"
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        create_res = await ac.post("/api/v1/investigations", json=inv_payload)
        assert create_res.status_code == 201
        inv_id = create_res.json()["investigation_id"]

        # 2. Check initial Agent 1 status (PENDING)
        status_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/market")
        assert status_res.status_code == 200
        assert status_res.json()["status"] == "PENDING"
        assert status_res.json()["agent_id"] == "agent_1_market_customer"

        # 3. Trigger Agent 1 execution
        run_res = await ac.post(f"/api/v1/investigations/{inv_id}/agents/market/run")
        assert run_res.status_code == 200
        report = run_res.json()
        assert report["business_name"] == "Autonomous Warehouse Forklift"
        assert "market_sizing" in report
        assert float(report["market_sizing"]["som"]["value"]) > 0

        # 4. Check completed status
        status_after = await ac.get(f"/api/v1/investigations/{inv_id}/agents/market")
        assert status_after.status_code == 200
        assert status_after.json()["status"] == "COMPLETED"

        # 5. Retrieve findings
        findings_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/market/findings")
        assert findings_res.status_code == 200
        findings = findings_res.json()
        assert len(findings) >= 2

        # 6. Retrieve evidence
        ev_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/market/evidence")
        assert ev_res.status_code == 200
        evidence_items = ev_res.json()
        assert len(evidence_items) > 0
