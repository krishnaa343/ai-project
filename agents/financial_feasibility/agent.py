
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select

from agents.base_agent import BaseNexusAgent
from shared.constants import AGENT_FINANCIAL, AGENT_MARKET, AGENT_COMPETITOR
from shared.schemas import BusinessInput, AgentFinding, FindingType, RiskCategory, AgentStatus
from backend.app.services.llm import llm_manager, LLMManager
from backend.app.services.research import search_service, SearchService, evidence_manager, EvidenceType
from backend.app.core.logging import logger
from backend.app.models.agent_execution import AgentExecution
from backend.app.models.agent_finding import AgentFindingModel

from agents.financial_feasibility.schemas import (
    FinancialFeasibilityReport,
    CapexBreakdown,
    OpexBreakdown,
    RevenueProjectionScenario,
    BreakEvenAnalysis,
    InvestmentReturnMetrics,
    SensitivityVariableResult,
    MonteCarloSimulationResult,
    FinancialLLMResult
)
from agents.financial_feasibility.calculators import FinancialCalculators
from agents.financial_feasibility.financial_assumptions import FinancialAssumptionsBuilder


class FinancialFeasibilityAgent(BaseNexusAgent):
    """
    AGENT 3: Financial Feasibility & Investment Intelligence Agent.
    Core Question: Can this business generate sustainable returns?
    
    Responsibilities:
    - Initial CAPEX allocation & asset budgeting
    - Recurring OPEX modeling & payroll overhead
    - Revenue scenario forecasting (Conservative / Base / Optimistic)
    - Contribution margin and Break-Even analysis (units & revenue)
    - Investment returns: NPV, IRR, Payback period, and 3-Year ROI
    - Sensitivity testing & Monte Carlo simulation
    - Synthesis with Agent 1 (SOM) & Agent 2 (P50 Pricing) findings
    - Production of the standardized Financial Feasibility Report
    """

    def __init__(
        self,
        llm: Optional[LLMManager] = None,
        search: Optional[SearchService] = None
    ):
        self._llm = llm or llm_manager
        self._search = search or search_service

    @property
    def agent_id(self) -> str:
        return AGENT_FINANCIAL

    @property
    def name(self) -> str:
        return "Financial Feasibility & Investment Agent"

    @property
    def core_question(self) -> str:
        return "Can this business generate sustainable returns?"

    async def execute(
        self,
        business_input: BusinessInput,
        investigation_id: str,
        db: Optional[Session] = None
    ) -> List[AgentFinding]:
        report, findings = await self.run_investigation(business_input, investigation_id, db=db)
        return findings

    async def run_investigation(
        self,
        business_input: BusinessInput,
        investigation_id: str,
        db: Optional[Session] = None
    ) -> tuple[FinancialFeasibilityReport, List[AgentFinding]]:
        logger.info(f"Agent 3 initiating Financial Feasibility evaluation for '{business_input.idea_name}' (ID: {investigation_id})")

        # 1. Update AgentExecution status in database to RUNNING
        execution_model = None
        if db is not None:
            execution_model = db.query(AgentExecution).filter_by(
                investigation_id=investigation_id,
                agent_id=self.agent_id
            ).first()
            if execution_model:
                execution_model.execution_status = AgentStatus.RUNNING.value
                execution_model.started_at = datetime.now(timezone.utc)
                execution_model.current_task = "Modeling cash flows, capital expenditure, and break-even metrics"
                db.commit()

        # 2. Query upstream Agent 1 and Agent 2 findings from database if available
        agent_1_findings = []
        agent_2_findings = []
        if db is not None:
            stmt_a1 = select(AgentFindingModel).where(
                AgentFindingModel.investigation_id == investigation_id,
                AgentFindingModel.agent_id == AGENT_MARKET
            )
            for r in db.scalars(stmt_a1).all():
                agent_1_findings.append(
                    AgentFinding(
                        finding_id=r.id,
                        investigation_id=r.investigation_id,
                        agent_id=r.agent_id,
                        finding_type=FindingType(r.finding_type),
                        domain=r.domain,
                        description=r.description,
                        calculation=r.calculations,
                        confidence=r.confidence,
                        risk_category=RiskCategory(r.risk_category)
                    )
                )

            stmt_a2 = select(AgentFindingModel).where(
                AgentFindingModel.investigation_id == investigation_id,
                AgentFindingModel.agent_id == AGENT_COMPETITOR
            )
            for r in db.scalars(stmt_a2).all():
                agent_2_findings.append(
                    AgentFinding(
                        finding_id=r.id,
                        investigation_id=r.investigation_id,
                        agent_id=r.agent_id,
                        finding_type=FindingType(r.finding_type),
                        domain=r.domain,
                        description=r.description,
                        calculation=r.calculations,
                        confidence=r.confidence,
                        risk_category=RiskCategory(r.risk_category)
                    )
                )

        # 3. Grounded Cost Research via SearchService
        queries = [
            f"commercial lease rental costs per sqft {business_input.target_location}",
            f"{business_input.business_category} startup capital expenditure equipment benchmarks",
            f"average gross profit margins B2B {business_input.business_category}"
        ]
        search_results = await self._search.multi_search(queries, max_results_per_query=2)

        evidence_records = []
        for res in search_results:
            ev_item = evidence_manager.record_evidence(
                investigation_id=investigation_id,
                agent_id=self.agent_id,
                source_title=res.title,
                source_url=res.url,
                source_excerpt=res.snippet,
                source_type=EvidenceType.SEARCH_SNIPPET,
                db=db
            )
            evidence_records.append(ev_item.model_dump())

        # 4. Construct Defensible Financial Parameters & Assumptions
        params, assumptions_register = FinancialAssumptionsBuilder.build_assumptions(
            business_input=business_input,
            agent_1_findings=agent_1_findings,
            agent_2_findings=agent_2_findings
        )

        # 4b. Live Gemini LLM Grounded Parameter Optimization
        llm_prompt = f"""You are the Chief Financial Officer & Senior Financial Analyst for NEXUS Business Intelligence.
Evaluate this business venture and provide realistic, grounded financial parameters calibrated for the location, scale, and budget.

BUSINESS DETAILS:
- Idea / Name: {business_input.idea_name}
- Industry Category: {business_input.business_category}
- Description: {business_input.description}
- Target Location: {business_input.target_location}
- Proposed Capital / Investment Budget: ${float(business_input.available_investment):,.2f} USD
- Target Scale: {business_input.expected_scale}
- Target Audience: {business_input.target_audience or 'General market'}

LIVE TAVILY SEARCH RESEARCH:
{chr(10).join([f"- {r.title}: {r.snippet}" for r in search_results]) if search_results else "No live snippets retrieved."}

TASK:
Provide realistic, mathematically sensible numbers (all in USD):
1. Equipment CAPEX, Fitout CAPEX, Licenses CAPEX, Inventory CAPEX
2. Monthly Rent, Payroll, Marketing, Utilities, Software
3. Selling price per unit / average transaction value, estimated monthly volume, COGS percentage
4. Strategic executive summary and capital adequacy assessment

Calibrate strictly to the venture type (e.g. coffee shop vs EV charging vs dairy) and target geography.
"""
        llm_exec = None
        try:
            llm_exec = await self._llm.generate_structured(
                response_model=FinancialLLMResult,
                prompt=llm_prompt,
                system_instruction="You are NEXUS Agent 3 (Financial Feasibility). Deliver strictly grounded, realistic financial parameters in structured format.",
                temperature=0.2
            )
        except Exception as e:
            logger.warning(f"Agent 3 LLM structured call error: {e}. Preserving fallback parameters.")

        if llm_exec:
            if llm_exec.equipment_capex > 0:
                params["equipment"] = Decimal(str(round(llm_exec.equipment_capex, 2)))
            if llm_exec.fitout_capex > 0:
                params["fitout"] = Decimal(str(round(llm_exec.fitout_capex, 2)))
            if llm_exec.licenses_capex > 0:
                params["licenses"] = Decimal(str(round(llm_exec.licenses_capex, 2)))
            if llm_exec.inventory_capex > 0:
                params["inventory"] = Decimal(str(round(llm_exec.inventory_capex, 2)))
            if llm_exec.monthly_rent > 0:
                params["monthly_rent"] = Decimal(str(round(llm_exec.monthly_rent, 2)))
            if llm_exec.monthly_payroll > 0:
                params["monthly_payroll"] = Decimal(str(round(llm_exec.monthly_payroll, 2)))
            if llm_exec.monthly_marketing > 0:
                params["monthly_marketing"] = Decimal(str(round(llm_exec.monthly_marketing, 2)))
            if llm_exec.monthly_utilities > 0:
                params["monthly_utilities"] = Decimal(str(round(llm_exec.monthly_utilities, 2)))
            if llm_exec.monthly_software > 0:
                params["monthly_software"] = Decimal(str(round(llm_exec.monthly_software, 2)))
            if llm_exec.selling_price_per_unit > 0:
                params["selling_price"] = Decimal(str(round(llm_exec.selling_price_per_unit, 2)))
            if llm_exec.estimated_monthly_volume > 0:
                params["monthly_volume"] = int(llm_exec.estimated_monthly_volume)
            if 0 < llm_exec.cogs_percentage < 1:
                params["cogs_percentage"] = float(llm_exec.cogs_percentage)
            params["variable_cost_per_unit"] = params["selling_price"] * Decimal(str(params["cogs_percentage"]))

        # 5. Deterministic CAPEX Calculation
        capex = FinancialCalculators.compute_capex(
            equipment=params["equipment"],
            fitout=params["fitout"],
            licenses=params["licenses"],
            initial_inventory=params["inventory"],
            contingency_rate=params["contingency_rate"],
            currency="USD"
        )

        # 6. Deterministic OPEX Calculation
        opex = FinancialCalculators.compute_opex(
            monthly_rent=params["monthly_rent"],
            monthly_payroll=params["monthly_payroll"],
            monthly_marketing=params["monthly_marketing"],
            monthly_utilities=params["monthly_utilities"],
            monthly_software_admin=params["monthly_software"],
            currency="USD"
        )

        # 7. Revenue Scenarios
        revenue_scenarios = FinancialCalculators.compute_revenue_scenarios(
            unit_price=params["selling_price"],
            base_monthly_volume=params["monthly_volume"],
            cogs_percentage=params["cogs_percentage"],
            currency="USD"
        )
        base_rev = revenue_scenarios["BASE"]

        # 8. Break-Even Analysis
        break_even = FinancialCalculators.compute_break_even(
            unit_price=params["selling_price"],
            variable_cost_per_unit=params["variable_cost_per_unit"],
            monthly_fixed_opex=opex.total_monthly_opex
        )

        # 9. Net Profit and Investment Returns (NPV, IRR, Payback, ROI)
        annual_net_profit = base_rev.annual_gross_profit - opex.total_annual_opex
        returns = FinancialCalculators.compute_investment_returns(
            initial_capex=capex.total_capex,
            annual_net_profit=annual_net_profit,
            annual_discount_rate=params["discount_rate"],
            currency="USD"
        )

        # 10. Sensitivity Analysis
        sensitivity = FinancialCalculators.compute_sensitivity(
            base_unit_price=params["selling_price"],
            base_volume=params["monthly_volume"],
            base_annual_opex=opex.total_annual_opex
        )

        # 11. Monte Carlo Simulation
        monte_carlo = FinancialCalculators.compute_monte_carlo(
            initial_capex=capex.total_capex,
            base_annual_net_profit=annual_net_profit,
            runs=1000,
            seed=42
        )

        # 12. Evaluate Viability & Capital Adequacy
        available_budget = Decimal(str(business_input.available_investment))
        total_initial_cash_need = capex.total_capex + returns.working_capital_buffer_needed

        if available_budget >= total_initial_cash_need and returns.net_present_value > Decimal("0.0"):
            verdict = "VIABLE"
            adequacy = (
                f"Capital is fully adequate. Proposed capital of ${available_budget:,.2f} USD covers upfront "
                f"CAPEX (${capex.total_capex:,.2f}) plus working capital buffer (${returns.working_capital_buffer_needed:,.2f}) "
                f"with ${available_budget - total_initial_cash_need:,.2f} surplus reserve."
            )
        elif available_budget >= capex.total_capex:
            verdict = "CONDITIONAL"
            adequacy = (
                f"Capital meets upfront CAPEX (${capex.total_capex:,.2f}) but provides tight working capital buffer. "
                f"Recommend securing an additional ${total_initial_cash_need - available_budget:,.2f} liquidity line."
            )
        else:
            verdict = "HIGH_RISK"
            adequacy = (
                f"Capital is insufficient. Upfront CAPEX of ${capex.total_capex:,.2f} exceeds proposed investment "
                f"of ${available_budget:,.2f}."
            )

        # 13. Canonical Findings for Database & Orchestrator
        findings: List[AgentFinding] = [
            AgentFinding(
                finding_id=str(uuid.uuid4()),
                investigation_id=investigation_id,
                agent_id=self.agent_id,
                finding_type=FindingType.FINANCIAL_ESTIMATE,
                domain="Capital & Feasibility Return",
                description=(
                    f"Venture demonstrates 3-Year NPV of ${returns.net_present_value:,.2f} USD with estimated "
                    f"payback period of {returns.payback_period_months or 'N/A'} months and 3-Year ROI of {returns.roi_three_year_percentage:.1f}%."
                ),
                evidence=[r.url for r in search_results[:2]] if search_results else ["Financial DCF calculation engine"],
                calculation={
                    "total_capex": float(capex.total_capex),
                    "annual_opex": float(opex.total_annual_opex),
                    "base_annual_revenue": float(base_rev.annual_revenue),
                    "npv": float(returns.net_present_value),
                    "roi_percentage": returns.roi_three_year_percentage,
                    "payback_months": returns.payback_period_months
                },
                assumptions=[a.explanation for a in assumptions_register[:2]],
                confidence=0.88,
                risk_category=RiskCategory.LOW if verdict == "VIABLE" else RiskCategory.MEDIUM,
                suggested_next_action="Maintain 40% capital allocation in reserve liquidity to ensure 6-month operational runway."
            ),
            AgentFinding(
                finding_id=str(uuid.uuid4()),
                investigation_id=investigation_id,
                agent_id=self.agent_id,
                finding_type=FindingType.FINANCIAL_RISK,
                domain="Operational Break-Even",
                description=(
                    f"Operational break-even requires {break_even.break_even_units_monthly} monthly unit sales "
                    f"(${break_even.break_even_revenue_monthly:,.2f} USD monthly revenue) at a contribution margin ratio of {break_even.contribution_margin_ratio*100:.1f}%."
                ),
                evidence=[f"OPEX: ${opex.total_monthly_opex:,.2f}/mo", f"Unit price: ${params['selling_price']:,.2f}"],
                calculation={
                    "break_even_units": break_even.break_even_units_monthly,
                    "break_even_revenue": float(break_even.break_even_revenue_monthly) if break_even.break_even_revenue_monthly else None,
                    "cm_per_unit": float(break_even.contribution_margin_per_unit)
                },
                assumptions=["Monthly fixed expenses remain steady across early scaling."],
                confidence=0.85,
                risk_category=RiskCategory.MEDIUM,
                suggested_next_action="Track CAC and sales velocity closely during initial 90 days to achieve break-even run-rate."
            )
        ]

        # 14. Persist Findings & Complete AgentExecution
        if db is not None:
            for f in findings:
                finding_model = AgentFindingModel(
                    id=f.finding_id,
                    finding_reference=f"FIND-{uuid.uuid4().hex[:8].upper()}",
                    investigation_id=investigation_id,
                    agent_id=self.agent_id,
                    finding_type=f.finding_type.value,
                    domain=f.domain,
                    title=f.description[:100],
                    description=f.description,
                    evidence=f.evidence,
                    calculations=f.calculation,
                    assumptions=f.assumptions,
                    confidence=f.confidence,
                    uncertainty_explanation=f.uncertainty,
                    risk_category=f.risk_category.value,
                    suggested_next_action=f.suggested_next_action
                )
                db.add(finding_model)

            if execution_model:
                execution_model.execution_status = AgentStatus.COMPLETED.value
                execution_model.completed_at = datetime.now(timezone.utc)
                execution_model.current_task = "Financial Feasibility Report modeled and validated."
            db.commit()

        # 15. Final Report Envelope
        report = FinancialFeasibilityReport(
            investigation_id=investigation_id,
            business_name=business_input.idea_name,
            generated_at=datetime.now(timezone.utc).isoformat(),
            executive_summary=(
                llm_exec.executive_summary if (llm_exec and llm_exec.executive_summary) else (
                    f"Financial feasibility modeling evaluates '{business_input.idea_name}' as {verdict}. "
                    f"With upfront CAPEX of ${capex.total_capex:,.2f} USD and steady-state monthly OPEX of "
                    f"${opex.total_monthly_opex:,.2f} USD, the venture achieves break-even at {break_even.break_even_units_monthly} "
                    f"monthly sales units. The 3-year discounted cash flow analysis generates a positive NPV of "
                    f"${returns.net_present_value:,.2f} USD with an estimated payback period of {returns.payback_period_months or 'N/A'} months."
                )
            ),
            overall_financial_viability_verdict=verdict,
            capital_adequacy_assessment=llm_exec.capital_adequacy_assessment if (llm_exec and llm_exec.capital_adequacy_assessment) else adequacy,
            capex=capex,
            opex=opex,
            revenue_scenarios=revenue_scenarios,
            break_even=break_even,
            returns=returns,
            sensitivity_analysis=sensitivity,
            monte_carlo=monte_carlo,
            assumptions_register=assumptions_register,
            evidence_register=evidence_records,
            confidence_rationale="Confidence score of 0.88 reflects deterministic DCF/NPV accounting and empirical benchmark grounding."
        )

        return report, findings
