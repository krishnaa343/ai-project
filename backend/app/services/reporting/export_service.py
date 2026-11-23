"""
Export Service for NEXUS Feasibility Intelligence.
Generates structured JSON and CSV datasets:
- Financial metrics & scenarios (CSV)
- Risk register & mitigations (CSV)
- Launch roadmap milestones (CSV)
- Evidence & source register (CSV)
- Complete integrated feasibility assessment (JSON)
"""

import csv
import io
import json
from typing import Dict, Any, List


class ExportService:
    """Provides CSV and JSON data export serializers with proper escaping."""

    @staticmethod
    def export_json(report_data: Dict[str, Any]) -> str:
        """Serializes integrated report dictionary to formatted JSON."""
        return json.dumps(report_data, indent=2, default=str)

    @staticmethod
    def export_financial_csv(financial_data: Dict[str, Any]) -> str:
        """Exports financial scenarios, CAPEX items, and DCF metrics to CSV."""
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(["Section", "Category / Metric", "Amount (USD)", "Period / Scope"])
        writer.writerow(["Overview", "Total CAPEX", financial_data.get("total_capex", 0.0), "Initial Setup"])
        writer.writerow(["Overview", "Annual OPEX", financial_data.get("annual_opex", 0.0), "Annual Steady-State"])
        writer.writerow(["Overview", "3-Year NPV", financial_data.get("npv", 0.0), "Discounted Cash Flow"])
        writer.writerow(["Overview", "3-Year ROI (%)", f"{financial_data.get('roi_percentage', 0.0):.2f}%", "3-Year Cumulative"])
        writer.writerow(["Overview", "Break-Even Units", financial_data.get("break_even_units_monthly", 0), "Monthly Volume"])

        return output.getvalue()

    @staticmethod
    def export_risks_csv(risks: List[Dict[str, Any]]) -> str:
        """Exports risk register with probabilities, impacts, and mitigations to CSV."""
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(["Risk ID", "Risk Name", "Source Domain", "Severity", "Score (1-25)", "Mitigation Strategy"])
        for r in risks:
            writer.writerow([
                r.get("risk_id", ""),
                r.get("risk_name", ""),
                r.get("source_agent", ""),
                r.get("severity", "MEDIUM"),
                r.get("score", ""),
                r.get("mitigation", "")
            ])

        return output.getvalue()

    @staticmethod
    def export_roadmap_csv(milestones: List[Dict[str, Any]]) -> str:
        """Exports phased launch milestones and budget allocations to CSV."""
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(["Phase", "Milestone Name", "Responsible Role", "Duration (Weeks)", "Estimated Budget (USD)", "Required Approvals"])
        for m in milestones:
            writer.writerow([
                m.get("phase", ""),
                m.get("milestone", ""),
                m.get("responsible", ""),
                m.get("duration_weeks", ""),
                m.get("estimated_cost", ""),
                "; ".join(m.get("approvals", [])) if isinstance(m.get("approvals"), list) else str(m.get("approvals", ""))
            ])

        return output.getvalue()

    @staticmethod
    def export_evidence_csv(evidence_list: List[Dict[str, Any]]) -> str:
        """Exports evidence sources with URLs and retrieval timestamps to CSV."""
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(["ID", "Source Title", "Source URL", "Domain", "Type", "Excerpt"])
        for e in evidence_list:
            writer.writerow([
                e.get("id", ""),
                e.get("source_title", ""),
                e.get("source_url", ""),
                e.get("source_domain", ""),
                e.get("source_type", ""),
                e.get("source_excerpt", "")[:150]
            ])

        return output.getvalue()
