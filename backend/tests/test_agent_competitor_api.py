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
async def test_agent_2_api_lifecycle(test_db):
    inv_payload = {
        "idea_name": "Autonomous Delivery Van Fleet",
        "description": "Last mile EV delivery for suburban logistics.",
        "target_location": "Austin, TX",
        "available_investment": 300000.0,
        "business_category": "Logistics & Automotive",
        "expected_scale": "SMALL",
        "target_audience": "Local merchants and e-commerce brands"
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        create_res = await ac.post("/api/v1/investigations", json=inv_payload)
        assert create_res.status_code == 201
        inv_id = create_res.json()["investigation_id"]

        # Initial Agent 2 status
        status_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/competitor")
        assert status_res.status_code == 200
        assert status_res.json()["status"] == "PENDING"
        assert status_res.json()["agent_id"] == "agent_2_competitor_strategic"

        # Execute Agent 2
        run_res = await ac.post(f"/api/v1/investigations/{inv_id}/agents/competitor/run")
        assert run_res.status_code == 200
        report = run_res.json()
        assert report["business_name"] == "Autonomous Delivery Van Fleet"
        assert len(report["competitors"]) >= 3
        assert "competitive_landscape" in report

        # Verify completed status
        status_after = await ac.get(f"/api/v1/investigations/{inv_id}/agents/competitor")
        assert status_after.status_code == 200
        assert status_after.json()["status"] == "COMPLETED"

        # Verify findings
        findings_res = await ac.get(f"/api/v1/investigations/{inv_id}/agents/competitor/findings")
        assert findings_res.status_code == 200
        assert len(findings_res.json()) >= 2
