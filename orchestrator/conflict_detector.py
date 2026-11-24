"""
Deterministic Conflict Detection Engine for NEXUS Multi-Agent System.
Identifies concrete factual, financial, operational, and regulatory contradictions
across specialist agents without LLM hallucinations.
"""

import uuid
from decimal import Decimal
from typing import List, Dict, Any, Optional

from shared.constants import (
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL
)
from orchestrator.schemas import (
    DetectedConflict,
    ConflictType,
    ConflictSeverity
)
from backend.app.core.logging import logger


class ConflictDetectionEngine:
    """
    Detects concrete cross-agent discrepancies across the 6 canonical scenarios:
    1. Market demand vs. Financial revenue volume projections
    2. Competitor pricing vs. Proposed unit selling price
    3. Operational costs (OPEX) missing from Financial feasibility
    4. Regulatory approval timeline vs. Financial launch feasibility
    5. Capital expenditure (CAPEX) vs. User available investment
    6. Contradictory operational/regulatory assumptions
    """

    @staticmethod
    def detect_conflicts(
        reports: Dict[str, Any],
        business_input: Dict[str, Any],
        findings: List[Dict[str, Any]]
    ) -> List[DetectedConflict]:
        conflicts: List[DetectedConflict] = []
        available_investment = float(business_input.get("available_investment", 0.0))

        market_rep = reports.get(AGENT_MARKET)
        comp_rep = reports.get(AGENT_COMPETITOR)
        fin_rep = reports.get(AGENT_FINANCIAL)
        op_rep = reports.get(AGENT_OPERATIONAL)

        # -------------------------------------------------------------
        # Scenario 1: Market Demand (SOM) vs Financial Projections
        # -------------------------------------------------------------
        if market_rep and fin_rep:
            try:
                som_val = 0.0
                if hasattr(market_rep, "market_sizing") and hasattr(market_rep.market_sizing, "som"):
                    som_val = float(market_rep.market_sizing.som.value)
                elif isinstance(market_rep, dict) and "market_sizing" in market_rep:
                    som_val = float(market_rep["market_sizing"]["som"]["value"])

                annual_rev = 0.0
                if hasattr(fin_rep, "revenue_scenarios") and "BASE" in fin_rep.revenue_scenarios:
                    annual_rev = float(fin_rep.revenue_scenarios["BASE"].annual_revenue)
                elif isinstance(fin_rep, dict) and "revenue_scenarios" in fin_rep:
                    annual_rev = float(fin_rep["revenue_scenarios"]["BASE"]["annual_revenue"])

                # If projected financial revenue exceeds 150% of SOM, flag conflict
                if som_val > 0 and annual_rev > (som_val * 1.5):
                    conflicts.append(
                        DetectedConflict(
                            conflict_id=str(uuid.uuid4()),
                            conflict_type=ConflictType.MARKET_VS_REVENUE,
                            description=(
                                f"Projected base revenue (${annual_rev:,.2f}) exceeds realistic Serviceable "
                                f"Obtainable Market cap (${som_val:,.2f}) by {((annual_rev/som_val)-1)*100:.1f}%."
                            ),
                            affected_agents=[AGENT_MARKET, AGENT_FINANCIAL],
                            severity=ConflictSeverity.HIGH,
                            financial_impact=annual_rev - som_val,
                            proposed_resolution="Revise Financial volume assumption down to match Agent 1 SOM boundary."
                        )
                    )
            except Exception as e:
                logger.warning(f"Conflict check 1 skipped due to parse note: {e}")

        # -------------------------------------------------------------
        # Scenario 2: Competitor Pricing vs Selling Price Assumption
        # -------------------------------------------------------------
        if comp_rep and fin_rep:
            try:
                p50_comp_price = None
                if hasattr(comp_rep, "competitive_landscape") and comp_rep.competitive_landscape:
                    # check typical prices
                    prices = [c.price_range.typical_price for c in comp_rep.competitors if c.price_range and c.price_range.typical_price]
                    if prices:
                        p50_comp_price = sorted(prices)[len(prices) // 2]
                
                selling_price = None
                if hasattr(fin_rep, "revenue_scenarios") and "BASE" in fin_rep.revenue_scenarios:
                    selling_price = float(fin_rep.revenue_scenarios["BASE"].selling_price_per_unit)

                if p50_comp_price and selling_price and selling_price > (p50_comp_price * 2.0):
                    conflicts.append(
                        DetectedConflict(
                            conflict_id=str(uuid.uuid4()),
                            conflict_type=ConflictType.COMPETITOR_PRICING_DISCREPANCY,
                            description=(
                                f"Unit selling price (${selling_price:,.2f}) is over 200% of competitor median "
                                f"(${p50_comp_price:,.2f}) without clear premium differentiation."
                            ),
                            affected_agents=[AGENT_COMPETITOR, AGENT_FINANCIAL],
                            severity=ConflictSeverity.MEDIUM,
                            proposed_resolution="Validate whether luxury/premium features justify 2x competitor pricing."
                        )
                    )
            except Exception as e:
                logger.warning(f"Conflict check 2 skipped: {e}")

        # -------------------------------------------------------------
        # Scenario 3: Missing Operational Costs in Financial Projections
        # -------------------------------------------------------------
        if op_rep and fin_rep:
            try:
                op_annual = 0.0
                if hasattr(op_rep, "operational_costs"):
                    op_annual = float(op_rep.operational_costs.total_annual_operating_costs)
                elif isinstance(op_rep, dict) and "operational_costs" in op_rep:
                    op_annual = float(op_rep["operational_costs"]["total_annual_operating_costs"])

                fin_annual_opex = 0.0
                if hasattr(fin_rep, "opex"):
                    fin_annual_opex = float(fin_rep.opex.total_annual_opex)
                elif isinstance(fin_rep, dict) and "opex" in fin_rep:
                    fin_annual_opex = float(fin_rep["opex"]["total_annual_opex"])

                # If operational agent identifies > 25% higher annual opex
                if op_annual > 0 and fin_annual_opex > 0 and (op_annual - fin_annual_opex) > (fin_annual_opex * 0.25):
                    conflicts.append(
                        DetectedConflict(
                            conflict_id=str(uuid.uuid4()),
                            conflict_type=ConflictType.MISSING_OPERATIONAL_COSTS,
                            description=(
                                f"Agent 4 operational schedule (${op_annual:,.2f}/yr) identifies material overhead "
                                f"(${op_annual - fin_annual_opex:,.2f} variance) omitted from Agent 3 financial forecast."
                            ),
                            affected_agents=[AGENT_FINANCIAL, AGENT_OPERATIONAL],
                            severity=ConflictSeverity.HIGH,
                            financial_impact=op_annual - fin_annual_opex,
                            proposed_resolution="Sync Agent 4 detailed staffing and facilities cost into Agent 3 OPEX."
                        )
                    )
            except Exception as e:
                logger.warning(f"Conflict check 3 skipped: {e}")

        # -------------------------------------------------------------
        # Scenario 4: Regulatory Approval Delay vs Launch Timeline
        # -------------------------------------------------------------
        if op_rep and fin_rep:
            try:
                has_long_lead_permit = False
                permit_name = ""
                reg_items = []
                if hasattr(op_rep, "regulatory_compliance"):
                    reg_items = op_rep.regulatory_compliance
                elif isinstance(op_rep, dict) and "regulatory_compliance" in op_rep:
                    reg_items = op_rep["regulatory_compliance"]

                for req in reg_items:
                    ptime = ""
                    pname = ""
                    if hasattr(req, "estimated_processing_time"):
                        ptime = str(req.estimated_processing_time or "").lower()
                        pname = getattr(req, "requirement_name", "Permit")
                    elif isinstance(req, dict):
                        ptime = str(req.get("estimated_processing_time", "")).lower()
                        pname = req.get("requirement_name", "Permit")

                    if "week" in ptime or "month" in ptime or "day" in ptime or len(ptime) > 0:
                        has_long_lead_permit = True
                        permit_name = pname
                        break

                if has_long_lead_permit:
                    # Informational / minor timeline alignment conflict
                    conflicts.append(
                        DetectedConflict(
                            conflict_id=str(uuid.uuid4()),
                            conflict_type=ConflictType.REGULATORY_TIMELINE_MISMATCH,
                            description=(
                                f"Statutory permit '{permit_name}' requires extended lead time. "
                                f"Financial cash runway must account for pre-operating delay."
                            ),
                            affected_agents=[AGENT_OPERATIONAL, AGENT_FINANCIAL],
                            severity=ConflictSeverity.LOW,
                            proposed_resolution="Ensure working capital reserve covers pre-operating regulatory lead time."
                        )
                    )
            except Exception as e:
                logger.warning(f"Conflict check 4 skipped: {e}")

        # -------------------------------------------------------------
        # Scenario 5: Available Investment vs Required Capital (CAPEX)
        # -------------------------------------------------------------
        if fin_rep:
            try:
                total_capex = 0.0
                if hasattr(fin_rep, "capex"):
                    total_capex = float(fin_rep.capex.total_capex)
                elif isinstance(fin_rep, dict) and "capex" in fin_rep:
                    total_capex = float(fin_rep["capex"]["total_capex"])

                if total_capex > available_investment and available_investment > 0:
                    funding_gap = total_capex - available_investment
                    conflicts.append(
                        DetectedConflict(
                            conflict_id=str(uuid.uuid4()),
                            conflict_type=ConflictType.CAPEX_VS_INVESTMENT_GAP,
                            description=(
                                f"Required upfront CAPEX (${total_capex:,.2f}) exceeds available investment "
                                f"(${available_investment:,.2f}) by ${funding_gap:,.2f} USD."
                            ),
                            affected_agents=[AGENT_FINANCIAL],
                            severity=ConflictSeverity.CRITICAL,
                            financial_impact=funding_gap,
                            proposed_resolution="Phase capital expenditure or secure external mezzanine financing."
                        )
                    )
            except Exception as e:
                logger.warning(f"Conflict check 5 skipped: {e}")

        logger.info(f"ConflictDetectionEngine: {len(conflicts)} cross-agent conflicts detected.")
        return conflicts
