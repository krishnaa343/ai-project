from fastapi import APIRouter, HTTPException, Depends, status, Response
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import select
import json
import uuid

from backend.app.database.dependencies import get_db
from backend.app.models.investigation import Investigation
from backend.app.models.evidence_source import EvidenceSource
from backend.app.models.generated_report import GeneratedReport
from backend.app.services.reporting.pdf_generator import PDFReportGenerator
from backend.app.services.reporting.export_service import ExportService
from orchestrator.schemas import IntegratedBusinessFeasibilityReport
from orchestrator.graph import nexus_graph
from backend.app.core.logging import logger

router = APIRouter(prefix="/investigations/{investigation_id}", tags=["Reporting & Export"])

# In-memory store for active generated reports if db is unconfigured or in-memory
_REPORT_CACHE: Dict[str, Dict[str, Any]] = {}


def _get_or_create_report(investigation_id: str, db: Session) -> Dict[str, Any]:
    """Helper to retrieve synthesized report or raise 404."""
    if investigation_id in _REPORT_CACHE:
        return _REPORT_CACHE[investigation_id]

    # Check orchestrator routes active state
    from backend.app.api.routes.orchestrator_routes import _ACTIVE_WORKFLOW_STATES
    if investigation_id in _ACTIVE_WORKFLOW_STATES and _ACTIVE_WORKFLOW_STATES[investigation_id].get("final_report"):
        rep = _ACTIVE_WORKFLOW_STATES[investigation_id]["final_report"]
        _REPORT_CACHE[investigation_id] = rep
        return rep

    # Check LangGraph checkpointer
    try:
        from orchestrator.graph import nexus_graph
        cp_state = nexus_graph.get_state({"configurable": {"thread_id": investigation_id}})
        if cp_state and cp_state.values and cp_state.values.get("final_report"):
            rep = cp_state.values["final_report"]
            _REPORT_CACHE[investigation_id] = rep
            return rep
    except Exception as e:
        logger.debug(f"Checkpointer state lookup failed for {investigation_id}: {e}")

    # Check database GeneratedReport record and on-disk files
    stmt = select(GeneratedReport).where(GeneratedReport.investigation_id == investigation_id)
    rep_record = db.scalar(stmt)
    if rep_record and rep_record.file_path:
        from pathlib import Path
        p = Path(rep_record.file_path)
        if p.exists() and p.suffix.lower() == ".json":
            try:
                with open(p, "r", encoding="utf-8") as f:
                    rep = json.load(f)
                    _REPORT_CACHE[investigation_id] = rep
                    return rep
            except Exception as e:
                logger.warning(f"Failed to read report JSON from {p}: {e}")

    # Check default reports directory
    from pathlib import Path
    fallback_p = Path("reports") / f"report_{investigation_id}.json"
    if fallback_p.exists():
        try:
            with open(fallback_p, "r", encoding="utf-8") as f:
                rep = json.load(f)
                _REPORT_CACHE[investigation_id] = rep
                return rep
        except Exception as e:
            logger.warning(f"Failed to read report JSON from {fallback_p}: {e}")

    raise HTTPException(status_code=404, detail="No synthesized report found. Execute LangGraph orchestration first.")


@router.get("/reports/integrated", response_model=IntegratedBusinessFeasibilityReport)
async def get_integrated_report_view(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Retrieves the integrated business feasibility assessment."""
    rep_data = _get_or_create_report(investigation_id, db)
    return IntegratedBusinessFeasibilityReport(**rep_data)


@router.post("/reports/generate", status_code=status.HTTP_201_CREATED)
async def generate_and_persist_report(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Persists generated report metadata to database."""
    from pathlib import Path

    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    rep_data = _get_or_create_report(investigation_id, db)

    reports_dir = Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)
    json_path = reports_dir / f"report_{investigation_id}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rep_data, f, indent=2, default=str)

    # Check if a report already exists for this investigation
    existing_rep = db.scalar(select(GeneratedReport).where(GeneratedReport.investigation_id == investigation_id))
    if existing_rep:
        existing_rep.file_path = str(json_path)
        existing_rep.report_status = "GENERATED"
        existing_rep.generated_at = datetime.now(timezone.utc)
        report_id = existing_rep.id
        title = existing_rep.report_title
    else:
        report_id = str(uuid.uuid4())
        title = f"Feasibility Assessment: {inv.business_name}"
        rep_model = GeneratedReport(
            id=report_id,
            investigation_id=investigation_id,
            report_title=title,
            report_type="INTEGRATED_FEASIBILITY",
            file_path=str(json_path),
            report_status="GENERATED",
            generated_at=datetime.now(timezone.utc)
        )
        db.add(rep_model)

    db.commit()

    return {
        "report_id": report_id,
        "investigation_id": investigation_id,
        "status": "GENERATED",
        "title": title
    }


@router.get("/reports/download/pdf")
async def download_pdf_report(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Streams print-ready, executive-grade PDF document."""
    stmt = select(Investigation).where(Investigation.id == investigation_id)
    inv = db.scalar(stmt)
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    rep_data = _get_or_create_report(investigation_id, db)

    inv_dict = {
        "id": inv.id,
        "business_name": inv.business_name,
        "business_category": inv.business_category,
        "target_location": inv.target_location,
        "investment_budget": float(inv.investment_budget),
        "expected_scale": inv.expected_business_scale
    }

    pdf_bytes = PDFReportGenerator.generate_pdf(
        investigation_data=inv_dict,
        synthesized_report=rep_data
    )

    clean_name = "".join(c for c in inv.business_name if c.isalnum() or c in (' ', '_', '-')).strip()
    filename = f"NEXUS_Feasibility_Report_{clean_name.replace(' ', '_')}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )


@router.get("/reports/export/json")
async def export_json_report(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Exports structured integrated report in formatted JSON."""
    rep_data = _get_or_create_report(investigation_id, db)
    json_str = ExportService.export_json(rep_data)

    return Response(
        content=json_str,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="nexus_report_{investigation_id[:8]}.json"'}
    )


@router.get("/exports/financial.csv")
async def export_financial_csv_endpoint(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Exports financial metrics and scenarios to CSV."""
    rep_data = _get_or_create_report(investigation_id, db)
    f_sum = rep_data.get("financial_feasibility_summary", {})
    csv_str = ExportService.export_financial_csv(f_sum)

    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="financial_feasibility_{investigation_id[:8]}.csv"'}
    )


@router.get("/exports/risks.csv")
async def export_risks_csv_endpoint(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Exports consolidated risk matrix to CSV."""
    rep_data = _get_or_create_report(investigation_id, db)
    risks = rep_data.get("consolidated_risks", [])
    csv_str = ExportService.export_risks_csv(risks)

    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="risk_matrix_{investigation_id[:8]}.csv"'}
    )


@router.get("/exports/roadmap.csv")
async def export_roadmap_csv_endpoint(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Exports launch roadmap milestones to CSV."""
    rep_data = _get_or_create_report(investigation_id, db)
    milestones = rep_data.get("action_plan_milestones", [])
    csv_str = ExportService.export_roadmap_csv(milestones)

    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="launch_roadmap_{investigation_id[:8]}.csv"'}
    )


@router.get("/exports/evidence.csv")
async def export_evidence_csv_endpoint(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Exports external intelligence citations to CSV."""
    stmt = select(EvidenceSource).where(EvidenceSource.investigation_id == investigation_id)
    records = db.scalars(stmt).all()
    evidence_dicts = [
        {
            "id": r.id,
            "source_title": r.source_title,
            "source_url": r.source_url,
            "source_domain": r.source_domain,
            "source_type": r.source_type,
            "source_excerpt": r.source_excerpt
        }
        for r in records
    ]
    csv_str = ExportService.export_evidence_csv(evidence_dicts)

    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="evidence_citations_{investigation_id[:8]}.csv"'}
    )
