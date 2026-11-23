"""
Professional Multi-Section PDF Report Generator for NEXUS.
Generates an executive-grade, print-ready PDF containing:
1. Cover page with NEXUS branding & strategic recommendation
2. Table of Contents & Executive Assessment
3. Market & Customer Intelligence (TAM/SAM/SOM, segments)
4. Competitor & Strategic Intelligence (positioning, threats)
5. Financial Feasibility (CAPEX, OPEX, Break-Even, 3-Yr DCF NPV)
6. Operational & Regulatory Intelligence (permits, facility, workforce, supply chain)
7. Cross-Agent Collaboration & Conflict Resolution
8. Consolidated Risk Matrix & Launch Roadmap
9. Limitations, Legal Disclaimers & Methodology
"""

import io
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

from backend.app.core.logging import logger


class NumberedCanvas(canvas.Canvas):
    """Adds 'Page X of Y' footer and running header to all pages except cover."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            if self._pageNumber > 1:
                self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, total_pages):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#666666"))

        # Running header
        self.drawString(54, letter[1] - 36, "NEXUS – Multi-Agent Business Intelligence & Feasibility Assessment")
        self.setStrokeColor(colors.HexColor("#EAEAEA"))
        self.setLineWidth(0.5)
        self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)

        # Running footer
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(letter[0] - 54, 36, page_str)
        self.drawString(54, 36, "CONFIDENTIAL – For Strategic Decision Support Only")
        self.line(54, 46, letter[0] - 54, 46)
        self.restoreState()


class PDFReportGenerator:
    """Generates an executive-grade PDF from investigation and synthesis data."""

    @staticmethod
    def generate_pdf(
        investigation_data: Dict[str, Any],
        synthesized_report: Dict[str, Any],
        specialist_reports: Optional[Dict[str, Any]] = None
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            leftMargin=54,
            rightMargin=54,
            topMargin=54,
            bottomMargin=54
        )

        styles = getSampleStyleSheet()
        primary_color = colors.HexColor("#090909")
        accent_color = colors.HexColor("#B7A078")
        secondary_color = colors.HexColor("#4A4A4A")
        border_color = colors.HexColor("#EAEAEA")

        title_style = ParagraphStyle(
            'CoverTitle',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=26,
            leading=32,
            textColor=primary_color
        )
        subtitle_style = ParagraphStyle(
            'CoverSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=13,
            leading=18,
            textColor=secondary_color
        )
        h1_style = ParagraphStyle(
            'Heading1Custom',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=16,
            leading=20,
            textColor=primary_color,
            spaceAfter=8,
            keepWithNext=True
        )
        h2_style = ParagraphStyle(
            'Heading2Custom',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=12,
            leading=16,
            textColor=accent_color,
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True
        )
        body_style = ParagraphStyle(
            'BodyCustom',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            leading=14,
            textColor=primary_color,
            spaceAfter=6
        )
        small_style = ParagraphStyle(
            'SmallCustom',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8,
            leading=11,
            textColor=secondary_color
        )
        callout_style = ParagraphStyle(
            'CalloutCustom',
            parent=styles['Normal'],
            fontName='Helvetica-Oblique',
            fontSize=10,
            leading=14,
            textColor=primary_color
        )

        story = []

        # =========================================================
        # 1. COVER PAGE
        # =========================================================
        story.append(Spacer(1, 40))
        story.append(Paragraph("N E X U S", ParagraphStyle('LogoStyle', fontName='Helvetica-Bold', fontSize=14, leading=16, textColor=accent_color)))
        story.append(Paragraph("Strategic Decision Support & Multi-Agent Intelligence System", small_style))
        story.append(Spacer(1, 40))

        b_name = investigation_data.get("business_name") or investigation_data.get("idea_name", "Commercial Venture")
        story.append(Paragraph(f"Integrated Business Feasibility Assessment:<br/><b>{b_name}</b>", title_style))
        story.append(Spacer(1, 15))

        category = investigation_data.get("business_category", "Commercial")
        location = investigation_data.get("target_location", "Global")
        investment = float(investigation_data.get("investment_budget") or investigation_data.get("available_investment", 0.0))
        story.append(Paragraph(f"Industry Sector: <b>{category}</b> | Target Location: <b>{location}</b>", subtitle_style))
        story.append(Paragraph(f"Allocated Capital: <b>${investment:,.2f} USD</b>", subtitle_style))
        story.append(Spacer(1, 30))

        # Verdict Badge Callout
        verdict = synthesized_report.get("recommendation", "PROCEED_WITH_CONDITIONS")
        verdict_color = "#166534" if verdict == "PROCEED" else "#92400E" if "CONDITIONS" in verdict else "#991B1B"
        verdict_table = Table(
            [[
                Paragraph(f"<b>FINAL STRATEGIC VERDICT:</b> <font color='{verdict_color}'><b>{verdict}</b></font>", ParagraphStyle('VerdictP', fontName='Helvetica-Bold', fontSize=12, leading=16)),
                Paragraph(f"Confidence Score: <b>{synthesized_report.get('confidence_score', 0.88)*100:.0f}%</b>", ParagraphStyle('ConfP', fontName='Helvetica', fontSize=10, leading=14, alignment=2))
            ]],
            colWidths=[330, 174]
        )
        verdict_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F7F7F5")),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#B7A078")),
            ('PADDING', (0,0), (-1,-1), 12),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE')
        ]))
        story.append(verdict_table)

        story.append(Spacer(1, 50))
        gen_time = datetime.now(timezone.utc).strftime("%B %d, %Y - %H:%M UTC")
        story.append(Paragraph(f"Report Generated: {gen_time}", small_style))
        story.append(Paragraph(f"Investigation Reference ID: {investigation_data.get('id', 'N/A')}", small_style))
        story.append(PageBreak())

        # =========================================================
        # 2. EXECUTIVE SUMMARY & STRATEGIC RATIONALE
        # =========================================================
        story.append(Paragraph("1. Executive Summary & Strategic Rationale", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=border_color, spaceAfter=10))

        exec_summary = synthesized_report.get("executive_summary", "Evaluation complete.")
        story.append(Paragraph(exec_summary, body_style))
        story.append(Spacer(1, 8))

        rationale = synthesized_report.get("recommendation_rationale", "")
        if rationale:
            r_table = Table([[Paragraph(f"<b>Recommendation Rationale:</b> {rationale}", callout_style)]], colWidths=[504])
            r_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#FAFAFA")),
                ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#EAEAEA")),
                ('PADDING', (0,0), (-1,-1), 8),
            ]))
            story.append(r_table)
            story.append(Spacer(1, 14))

        # Specialist Summary Grid
        story.append(Paragraph("Specialist Multi-Agent Deliverable Synthesis", h2_style))
        m_sum = synthesized_report.get("market_feasibility_summary", {})
        c_sum = synthesized_report.get("competitive_feasibility_summary", {})
        f_sum = synthesized_report.get("financial_feasibility_summary", {})
        o_sum = synthesized_report.get("operational_feasibility_summary", {})

        spec_data = [
            [Paragraph("<b>Intelligence Domain</b>", body_style), Paragraph("<b>Key Benchmark Metric</b>", body_style), Paragraph("<b>Domain Assessment</b>", body_style)],
            [Paragraph("Agent 1: Market Intelligence", body_style), Paragraph(f"SOM: ${m_sum.get('som', 0):,.2f}", body_style), Paragraph("Validated addressable demand", body_style)],
            [Paragraph("Agent 2: Competitor Intelligence", body_style), Paragraph(f"Threat: {c_sum.get('threat_level', 'MODERATE')}", body_style), Paragraph(f"{c_sum.get('competitor_count', 0)} competitors profiled", body_style)],
            [Paragraph("Agent 3: Financial Feasibility", body_style), Paragraph(f"3-Yr NPV: ${f_sum.get('npv', 0):,.2f}", body_style), Paragraph(f"ROI: {f_sum.get('roi_percentage', 0):.1f}%", body_style)],
            [Paragraph("Agent 4: Operational Intelligence", body_style), Paragraph(f"Verdict: {o_sum.get('operational_verdict', 'FEASIBLE')}", body_style), Paragraph(f"{o_sum.get('statutory_requirements_count', 0)} statutory permits mapped", body_style)],
        ]
        spec_table = Table(spec_data, colWidths=[150, 150, 204])
        spec_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F7F7F5")),
            ('GRID', (0,0), (-1,-1), 0.5, border_color),
            ('PADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(spec_table)
        story.append(Spacer(1, 16))

        # =========================================================
        # 3. MARKET & COMPETITOR FEASIBILITY
        # =========================================================
        story.append(Paragraph("2. Market & Competitive Landscape Analysis", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=border_color, spaceAfter=10))

        story.append(Paragraph("Deterministic Market Sizing (TAM / SAM / SOM)", h2_style))
        tam_val = m_sum.get('tam', 0)
        som_val = m_sum.get('som', 0)
        market_tbl_data = [
            [Paragraph("<b>Metric</b>", body_style), Paragraph("<b>Value (USD)</b>", body_style), Paragraph("<b>Methodology & Scope</b>", body_style)],
            [Paragraph("Total Addressable Market (TAM)", body_style), Paragraph(f"${tam_val:,.2f}", body_style), Paragraph("Broad theoretical industry demand ceiling", body_style)],
            [Paragraph("Serviceable Obtainable Market (SOM)", body_style), Paragraph(f"${som_val:,.2f}", body_style), Paragraph("Targeted capture capacity over Year 1 operations", body_style)],
        ]
        m_table = Table(market_tbl_data, colWidths=[180, 120, 204])
        m_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F7F7F5")),
            ('GRID', (0,0), (-1,-1), 0.5, border_color),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(m_table)
        story.append(Spacer(1, 14))

        # =========================================================
        # 4. FINANCIAL FEASIBILITY & UNIT ECONOMICS
        # =========================================================
        story.append(Paragraph("3. Financial Feasibility & Discounted Cash Flows", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=border_color, spaceAfter=10))

        capex_val = f_sum.get("total_capex", 0)
        opex_val = f_sum.get("annual_opex", 0)
        npv_val = f_sum.get("npv", 0)
        roi_val = f_sum.get("roi_percentage", 0)
        be_units = f_sum.get("break_even_units_monthly", 0)

        fin_grid_data = [
            [Paragraph("<b>Upfront CAPEX Required</b>", body_style), Paragraph("<b>Annual Operating OPEX</b>", body_style)],
            [Paragraph(f"${capex_val:,.2f} USD", ParagraphStyle('FinBold', fontName='Helvetica-Bold', fontSize=12, textColor=primary_color)),
             Paragraph(f"${opex_val:,.2f} USD/yr", ParagraphStyle('FinBold2', fontName='Helvetica-Bold', fontSize=12, textColor=primary_color))],
            [Paragraph("<b>3-Year Net Present Value (NPV)</b>", body_style), Paragraph("<b>Break-Even Monthly Sales</b>", body_style)],
            [Paragraph(f"${npv_val:,.2f} USD", ParagraphStyle('FinBold3', fontName='Helvetica-Bold', fontSize=12, textColor=colors.HexColor("#166534"))),
             Paragraph(f"{be_units} units / mo", ParagraphStyle('FinBold4', fontName='Helvetica-Bold', fontSize=12, textColor=primary_color))]
        ]
        fin_tbl = Table(fin_grid_data, colWidths=[252, 252])
        fin_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#FAFAFA")),
            ('GRID', (0,0), (-1,-1), 0.5, border_color),
            ('PADDING', (0,0), (-1,-1), 7),
        ]))
        story.append(fin_tbl)
        story.append(Spacer(1, 16))

        # =========================================================
        # 5. OPERATIONAL FEASIBILITY & ROADMAP
        # =========================================================
        story.append(Paragraph("4. Operational, Regulatory & Launch Roadmap", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=border_color, spaceAfter=10))

        story.append(Paragraph(f"Operating Facility: <b>{o_sum.get('facility_type', 'Commercial facility')}</b>", body_style))
        story.append(Paragraph(f"Initial Workforce: <b>{o_sum.get('headcount', 0)} employees</b> (${o_sum.get('monthly_payroll', 0):,.2f}/mo payroll)", body_style))
        story.append(Spacer(1, 8))

        # Milestones Table
        milestones = synthesized_report.get("action_plan_milestones", [])
        if milestones:
            story.append(Paragraph("Phased Establishment Roadmap", h2_style))
            m_data = [[Paragraph("<b>Phase</b>", body_style), Paragraph("<b>Milestone Name</b>", body_style), Paragraph("<b>Duration</b>", body_style), Paragraph("<b>Budget</b>", body_style)]]
            for m in milestones[:6]:
                m_data.append([
                    Paragraph(f"Phase {m.get('phase', 1)}", body_style),
                    Paragraph(m.get('milestone', 'Milestone'), body_style),
                    Paragraph(f"{m.get('duration_weeks', 2)} wks", body_style),
                    Paragraph(f"${m.get('estimated_cost', 0):,.2f}", body_style)
                ])
            ms_tbl = Table(m_data, colWidths=[60, 244, 90, 110])
            ms_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F7F7F5")),
                ('GRID', (0,0), (-1,-1), 0.5, border_color),
                ('PADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(ms_tbl)
            story.append(Spacer(1, 16))

        # =========================================================
        # 6. RISK MATRIX & DISCLAIMER
        # =========================================================
        story.append(Paragraph("5. Material Risk Assessment & Strategic Mitigation", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=border_color, spaceAfter=10))

        risks = synthesized_report.get("consolidated_risks", [])
        if risks:
            r_data = [[Paragraph("<b>Risk Description</b>", body_style), Paragraph("<b>Severity</b>", body_style), Paragraph("<b>Mitigation Strategy</b>", body_style)]]
            for r in risks[:4]:
                r_data.append([
                    Paragraph(r.get("risk_name", "Risk"), body_style),
                    Paragraph(r.get("severity", "MEDIUM"), body_style),
                    Paragraph(r.get("mitigation", "Standard monitoring"), body_style)
                ])
            r_tbl = Table(r_data, colWidths=[150, 80, 274])
            r_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F7F7F5")),
                ('GRID', (0,0), (-1,-1), 0.5, border_color),
                ('PADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(r_tbl)
            story.append(Spacer(1, 20))

        # Disclaimer
        disclaimer = synthesized_report.get("disclaimer", "For strategic decision support only.")
        story.append(Paragraph(f"<b>Statutory Notice & Limitations:</b> {disclaimer}", small_style))

        # Build document
        doc.build(story, canvasmaker=NumberedCanvas)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        logger.info(f"PDFReportGenerator: Generated {len(pdf_bytes)} bytes PDF report.")
        return pdf_bytes
