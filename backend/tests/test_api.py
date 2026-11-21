import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.database.base import Base
from backend.app.database.dependencies import get_db


@pytest.fixture(scope="function")
def test_db_override():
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
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["application"] == "NEXUS"
    assert "database_connected" in data
    assert "database_configured" in data


@pytest.mark.asyncio
async def test_investigation_lifecycle_persistence(test_db_override):
    payload = {
        "idea_name": "Autonomous Drone Fleet",
        "description": "High-altitude wildfire detection and tracking drones.",
        "target_location": "California, USA",
        "available_investment": 150000.0,
        "business_category": "Hardware & Defense",
        "expected_scale": "SMALL",
        "target_audience": "Forestry and fire response departments"
    }
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        create_res = await ac.post("/api/v1/investigations", json=payload)
        assert create_res.status_code == 201
        created_data = create_res.json()
        inv_id = created_data["investigation_id"]
        assert created_data["investigation_reference"].startswith("INV-")
        assert created_data["business_input"]["idea_name"] == "Autonomous Drone Fleet"
        assert len(created_data["agents_assigned"]) == 4

        # Query detail endpoint
        get_res = await ac.get(f"/api/v1/investigations/{inv_id}")
        assert get_res.status_code == 200
        detail_data = get_res.json()
        assert detail_data["investigation_id"] == inv_id
        assert detail_data["business_input"]["available_investment"] == 150000.0

        # Query list endpoint
        list_res = await ac.get("/api/v1/investigations")
        assert list_res.status_code == 200
        items = list_res.json()
        assert len(items) == 1
        assert items[0]["investigation_id"] == inv_id
