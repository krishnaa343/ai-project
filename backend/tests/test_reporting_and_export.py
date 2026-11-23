"""
Phase 9 – Reporting & Export Unit and Integration Tests.
Tests PDF generator, CSV/JSON export services, and reporting API endpoints.
"""

import pytest
import io
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.database.base import Base
from backend.app.database.dependencies import get_db
from backend.app.services.reporting.pdf_generator import PDFReportGenerator
from backend.app.services.reporting.export_service import ExportService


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


class TestReportingServices:
    def test_pdf_generation_output(self):
        inv_data = {
            "id": "test-inv-pdf",
            "business_name": "SkyDrone Inspections",
            "business_category": "Aviation Robotics",
            "target_location": "Phoenix, Arizona",
            "available_investment": 200000.0,
            "expected_scale": "SMALL"
        }
        synthesized_rep = {
            "recommendation": "PROCEED",
            "confidence_score": 0.90,
            "executive_summary": "High commercial feasibility with established utility clients.",
            "recommendation_rationale": "Strong unit economics and validated addressable market.",
            "market_feasibility_summary": {"som": 450000.0, "tam": 12000000.0},
            "competitive_feasibility_summary": {"threat_level": "MODERATE", "competitor_count": 4},
            "financial_feasibility_summary": {
                "total_capex": 120000.0,
                "annual_opex": 150000.0,
                "npv": 85000.0,
                "roi_percentage": 142.5,
                "break_even_units_monthly": 25
            },
            "operational_feasibility_summary": {
                "operational_verdict": "FEASIBLE",
                "statutory_requirements_count": 3,
                "facility_type": "Commercial Hangar",
                "headcount": 4,
                "monthly_payroll": 16000.0
            },
            "action_plan_milestones": [
                {"phase": 1, "milestone": "FAA Part 107 Licensure", "responsible": "Chief Pilot", "duration_weeks": 3, "estimated_cost": 1500.0}
            ],
            "consolidated_risks": [
                {"risk_name": "Airspace Waiver Delays", "severity": "HIGH", "mitigation": "Submit 90-day advance filings."}
            ],
            "disclaimer": "For strategic planning only."
        }

        pdf_bytes = PDFReportGenerator.generate_pdf(inv_data, synthesized_rep)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 2000  # Multi-page PDF generated
        assert pdf_bytes.startswith(b"%PDF")

    def test_export_service_csvs_and_json(self):
        rep = {
            "recommendation": "PROCEED",
            "financial_feasibility_summary": {"total_capex": 100000.0, "annual_opex": 60000.0, "npv": 45000.0, "roi_percentage": 120.0, "break_even_units_monthly": 15},
            "consolidated_risks": [{"risk_id": "R1", "risk_name": "Test Risk", "source_agent": "A1", "severity": "LOW", "score": 4, "mitigation": "Mitigate"}],
            "action_plan_milestones": [{"phase": 1, "milestone": "Permits", "responsible": "Lead", "duration_weeks": 2, "estimated_cost": 500.0, "approvals": ["City"]}]
        }

        json_out = ExportService.export_json(rep)
        assert "PROCEED" in json_out

        fin_csv = ExportService.export_financial_csv(rep["financial_feasibility_summary"])
        assert "Total CAPEX" in fin_csv
        assert "100000.0" in fin_csv

        risks_csv = ExportService.export_risks_csv(rep["consolidated_risks"])
        assert "Test Risk" in risks_csv

        road_csv = ExportService.export_roadmap_csv(rep["action_plan_milestones"])
        assert "Permits" in road_csv


@pytest.mark.asyncio
async def test_reporting_api_endpoints(test_db):
    inv_payload = {
        "idea_name": "SolarClean Autonomous Robots",
        "description": "Robotic solar panel cleaning systems for utility-scale desert solar farms.",
        "target_location": "Las Vegas, Nevada",
        "available_investment": 350000.0,
        "business_category": "CleanTech & Robotics",
        "expected_scale": "SMALL",
        "target_audience": "Utility Solar Asset Managers"
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Create investigation
        create_res = await ac.post("/api/v1/investigations", json=inv_payload)
        assert create_res.status_code == 201
        inv_id = create_res.json()["investigation_id"]

        # 2. Run LangGraph Orchestrator to generate report
        orch_res = await ac.post(f"/api/v1/investigations/{inv_id}/orchestrate/run")
        assert orch_res.status_code == 200

        # 3. Retrieve synthesized report view
        rep_view = await ac.get(f"/api/v1/investigations/{inv_id}/reports/integrated")
        assert rep_view.status_code == 200
        assert rep_view.json()["business_name"] == "SolarClean Autonomous Robots"

        # 4. Download PDF
        pdf_res = await ac.get(f"/api/v1/investigations/{inv_id}/reports/download/pdf")
        assert pdf_res.status_code == 200
        assert pdf_res.headers["content-type"] == "application/pdf"
        assert len(pdf_res.content) > 1000
        assert pdf_res.content.startswith(b"%PDF")

        # 5. Export JSON
        json_res = await ac.get(f"/api/v1/investigations/{inv_id}/reports/export/json")
        assert json_res.status_code == 200
        assert json_res.headers["content-type"] == "application/json"

        # 6. Export Financial CSV
        fin_res = await ac.get(f"/api/v1/investigations/{inv_id}/exports/financial.csv")
        assert fin_res.status_code == 200
        assert "text/csv" in fin_res.headers["content-type"]

        # 7. Export Risks CSV
        risk_res = await ac.get(f"/api/v1/investigations/{inv_id}/exports/risks.csv")
        assert risk_res.status_code == 200

        # 8. Export Roadmap CSV
        road_res = await ac.get(f"/api/v1/investigations/{inv_id}/exports/roadmap.csv")
        assert road_res.status_code == 200

        # 9. Export Evidence CSV
        ev_res = await ac.get(f"/api/v1/investigations/{inv_id}/exports/evidence.csv")
        assert ev_res.status_code == 200
