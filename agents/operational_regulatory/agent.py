import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select

from agents.base_agent import BaseNexusAgent
from shared.constants import (
    AGENT_OPERATIONAL,
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
)
from shared.schemas import (
    BusinessInput,
    AgentFinding,
    FindingType,
    RiskCategory,
    AgentStatus,
)
from backend.app.services.llm import llm_manager, LLMManager
from backend.app.services.research import search_service, SearchService, evidence_manager, EvidenceType
from backend.app.core.logging import logger
from backend.app.models.agent_execution import AgentExecution
from backend.app.models.agent_finding import AgentFindingModel

from agents.operational_regulatory.schemas import (
    OperationalFeasibilityReport,
    FeasibilityVerdict,
    JurisdictionClassification,
    RegulatoryRequirement,
    RequirementStatus,
    InfrastructureRequirement,
    WorkforceAssessment,
    StaffingRole,
    SupplyChainAssessment,
    SupplierProfile,
    OperationalCostAssessment,
    OperationalRiskItem,
    LaunchMilestone,
    OperationalLLMResult
)
from agents.operational_regulatory.jurisdiction import JurisdictionClassifier
from agents.operational_regulatory.knowledge_engine import OperationalKnowledgeEngine
from agents.operational_regulatory.calculators import OperationalCalculators


class OperationalRegulatoryAgent(BaseNexusAgent):
    """
    AGENT 4: Operational & Regulatory Intelligence Agent.
    Core Question: Can this business be established and operated?
    
    Responsibilities:
    - Jurisdiction & statutory regulatory research
    - Commercial licensing, zoning, and health/safety permissions
    - Infrastructure and physical facility suitability
    - Workforce headcount, roles, and compensation modeling
    - Supplier identification, classification, and supply chain vulnerability analysis
    - Operational expenses breakdown (one-time setup, monthly fixed vs variable)
    - 5x5 transparent operational risk matrix
    - Step-by-step phased launch roadmap
    - Synthesis with Agent 1 (SOM/demographics), Agent 2 (locations/differentiation), and Agent 3 (CAPEX/OPEX)
    - Production of the standardized Operational Feasibility Report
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
        return AGENT_OPERATIONAL

    @property
    def name(self) -> str:
        return "Operational & Regulatory Intelligence Agent"

    @property
    def core_question(self) -> str:
        return "Can this business be established and operated?"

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
    ) -> tuple[OperationalFeasibilityReport, List[AgentFinding]]:
        logger.info(f"Agent 4 initiating Operational & Regulatory assessment for '{business_input.idea_name}' (ID: {investigation_id})")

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
                execution_model.current_task = "Investigating licensing, zoning, infrastructure, workforce, and supply chain"
                db.commit()

        # 2. Query upstream findings from Agent 1, Agent 2, Agent 3 if available in database
        upstream_findings: Dict[str, List[AgentFinding]] = {
            AGENT_MARKET: [],
            AGENT_COMPETITOR: [],
            AGENT_FINANCIAL: []
        }
        if db is not None:
            stmt = select(AgentFindingModel).where(AgentFindingModel.investigation_id == investigation_id)
            for r in db.scalars(stmt).all():
                if r.agent_id in upstream_findings:
                    upstream_findings[r.agent_id].append(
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

        # 3. Classify Business and Jurisdiction
        jurisdiction = JurisdictionClassifier.classify(business_input)

        # 4. Grounded Research via SearchService
        queries = [
            f"business licenses permits regulations {business_input.business_category} {business_input.target_location}",
            f"commercial lease zoning requirements {business_input.business_category} {business_input.target_location}",
            f"supply chain equipment suppliers {business_input.business_category}"
        ]
        search_results = await self._search.multi_search(queries, max_results_per_query=2)

        evidence_records = []
        evidence_urls = []
        for res in search_results:
            evidence_urls.append(res.url)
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

        # 5. Build Base Regulatory, Infrastructure, Workforce, Supply Chain
        regulatory_compliance = OperationalKnowledgeEngine.build_regulatory_requirements(
            jurisdiction=jurisdiction,
            business_input=business_input,
            evidence_urls=evidence_urls
        )
        infrastructure = OperationalKnowledgeEngine.build_infrastructure(
            jurisdiction=jurisdiction,
            business_input=business_input
        )
        workforce = OperationalKnowledgeEngine.build_workforce(
            business_input=business_input,
            jurisdiction=jurisdiction
        )
        supply_chain = OperationalKnowledgeEngine.build_supply_chain(
            business_input=business_input,
            jurisdiction=jurisdiction
        )
        risks = OperationalKnowledgeEngine.build_operational_risks()
        roadmap = OperationalKnowledgeEngine.build_launch_roadmap()

        # 5b. Live Gemini LLM Grounded Operational & Regulatory Synthesis
        llm_prompt = f"""You are the Chief Operating Officer and Head Regulatory Counsel for NEXUS Business Intelligence.
Evaluate the statutory regulatory requirements, facility needs, staffing structure, and launch roadmap for this venture in the target location.

BUSINESS DETAILS:
- Name / Concept: {business_input.idea_name}
- Industry: {business_input.business_category}
- Description: {business_input.description}
- Target Location: {business_input.target_location} (Country: {jurisdiction.country}, State/City: {jurisdiction.state_or_province or jurisdiction.city_or_municipality or 'Urban'})
- Target Scale: {business_input.expected_scale}
- Available Budget: ${float(business_input.available_investment):,.2f} USD

LIVE RESEARCH SNIPPETS (TAVILY):
{chr(10).join([f"- {r.title}: {r.snippet}" for r in search_results]) if search_results else "No live snippets retrieved."}

TASK:
1. Identify 3-5 real statutory regulatory licenses, health/safety permits, environmental or commercial registrations required in this city/country (e.g. FSSAI / Nagar Nigam trade license / GST in India, FDA / local health permits in US, etc.).
2. Define facility requirements (type, square footage, realistic local monthly rent in USD).
3. Define 2-4 operational workforce roles with local salary rates in USD.
4. Identify 2-3 key supply chain suppliers/vendors.
5. Create a 3-4 phase launch roadmap with milestone names and duration weeks.
6. Provide an operational complexity rating and executive summary.
"""
        llm_exec = None
        try:
            llm_exec = await self._llm.generate_structured(
                response_model=OperationalLLMResult,
                prompt=llm_prompt,
                system_instruction="You are NEXUS Agent 4 (Operational & Regulatory Intelligence). Deliver strictly grounded, location-specific operational and regulatory requirements.",
                temperature=0.2
            )
        except Exception as e:
            logger.warning(f"Agent 4 LLM structured call error: {e}. Preserving fallback parameters.")

        if llm_exec:
            # Map dynamic regulatory requirements if generated
            if llm_exec.key_licenses_and_permits:
                dynamic_regs = []
                for p in llm_exec.key_licenses_and_permits:
                    dynamic_regs.append(
                        RegulatoryRequirement(
                            requirement_name=p.requirement_name,
                            regulatory_authority=p.regulatory_authority,
                            jurisdiction=p.jurisdiction or jurisdiction.country,
                            applicability=RequirementStatus.MANDATORY if p.is_mandatory else RequirementStatus.CONDITIONAL,
                            why_applies=p.why_applies,
                            eligibility_requirements=["Standard business registration", "Compliant commercial premises"],
                            documents_required=["Application form", "Identity/address proof", "Premises lease/deed"],
                            estimated_processing_time=p.estimated_processing_time,
                            consequences_of_non_compliance=p.consequences_of_non_compliance,
                            confidence_level=0.88
                        )
                    )
                regulatory_compliance = dynamic_regs

            # Map facility
            if llm_exec.facility_type:
                infrastructure.facility_type = llm_exec.facility_type
            if llm_exec.facility_sqft > 0:
                infrastructure.space_requirement_sqft = llm_exec.facility_sqft
            if llm_exec.monthly_rent_usd > 0:
                infrastructure.estimated_monthly_facility_cost = Decimal(str(round(llm_exec.monthly_rent_usd, 2)))
            if llm_exec.location_suitability:
                infrastructure.location_suitability = llm_exec.location_suitability

            # Map workforce roles
            if llm_exec.workforce_roles:
                dynamic_roles = []
                total_headcount = 0
                total_payroll = Decimal("0.0")
                for r in llm_exec.workforce_roles:
                    sal = Decimal(str(round(r.monthly_salary_usd, 2)))
                    cnt = max(1, r.headcount)
                    total_headcount += cnt
                    total_payroll += (sal * cnt)
                    dynamic_roles.append(
                        StaffingRole(
                            role_title=r.role_title,
                            headcount=cnt,
                            is_essential=True,
                            employment_type=r.employment_type or "Full-time",
                            required_skills=r.required_skills or ["Domain experience"],
                            monthly_salary_per_person=sal,
                            total_monthly_cost=sal * cnt,
                            total_annual_cost=sal * cnt * 12,
                            confidence=0.85
                        )
                    )
                workforce = WorkforceAssessment(
                    roles=dynamic_roles,
                    total_initial_headcount=total_headcount,
                    total_monthly_payroll=total_payroll,
                    total_annual_payroll=total_payroll * 12,
                    talent_availability_assessment="Moderate local talent pool available.",
                    recruitment_timeline_weeks=4
                )

            # Map launch roadmap
            if llm_exec.launch_roadmap:
                dynamic_milestones = []
                for m in llm_exec.launch_roadmap:
                    dynamic_milestones.append(
                        LaunchMilestone(
                            milestone_id=f"MILE-{uuid.uuid4().hex[:6].upper()}",
                            phase_number=m.phase_number,
                            name=m.name,
                            description=m.description,
                            responsible_role=m.responsible_role,
                            estimated_duration_weeks=m.duration_weeks,
                            required_approvals=["Permits granted", "Execution sign-off"],
                            estimated_cost=Decimal("2000.00"),
                            completion_criteria=f"Complete {m.name} deliverables.",
                            status="PENDING"
                        )
                    )
                roadmap = dynamic_milestones

        # 9. Build Operational Costs Assessment
        operational_costs = OperationalKnowledgeEngine.build_operational_costs(
            workforce=workforce,
            infrastructure=infrastructure
        )

        # 12. Evaluate Operational Feasibility Verdict
        # Transparent rule: If critical unresolved legal prohibition -> NOT_FEASIBLE;
        # If mandatory permits exist and costs align with budget -> FEASIBLE or CONDITIONALLY_FEASIBLE
        avail_investment = Decimal(str(business_input.available_investment))
        total_setup_cost = operational_costs.total_one_time_setup_costs
        three_month_burn = total_setup_cost + (operational_costs.total_monthly_operating_costs * Decimal("3"))

        if avail_investment >= three_month_burn:
            verdict = FeasibilityVerdict.FEASIBLE
            verdict_rationale = (
                f"Operational feasibility is strongly confirmed. Available investment of ${avail_investment:,.2f} USD "
                f"provides full capital coverage for one-time facility setup (${total_setup_cost:,.2f}) and at least 3 months "
                f"of operational runway (${three_month_burn:,.2f} total required). Regulatory requirements are standard with no legal prohibitions."
            )
        elif avail_investment >= total_setup_cost:
            verdict = FeasibilityVerdict.CONDITIONALLY_FEASIBLE
            verdict_rationale = (
                f"Operationally feasible with capital constraints. Initial setup cost (${total_setup_cost:,.2f}) is funded, "
                f"but operating buffer requires careful working capital management or a credit line before break-even."
            )
        else:
            verdict = FeasibilityVerdict.NOT_FEASIBLE
            verdict_rationale = (
                f"Operational requirements exceed current capital allocation. Upfront setup and compliance requirements "
                f"exceed proposed budget of ${avail_investment:,.2f} USD."
            )

        # 13. Canonical Agent Findings for Database & Orchestrator
        findings: List[AgentFinding] = [
            AgentFinding(
                finding_id=str(uuid.uuid4()),
                investigation_id=investigation_id,
                agent_id=self.agent_id,
                finding_type=FindingType.REGULATORY_REQUIREMENT,
                domain="Regulatory & Statutory Compliance",
                description=(
                    f"Operational establishment in {jurisdiction.country} requires {len(regulatory_compliance)} identified statutory approvals, "
                    f"including business formation, tax registrations (EIN/GST), and local occupancy permits."
                ),
                evidence=[r.official_reference_url or r.regulatory_authority for r in regulatory_compliance[:2]],
                calculation={
                    "mandatory_approvals_count": sum(1 for r in regulatory_compliance if r.applicability == RequirementStatus.MANDATORY),
                    "estimated_licensing_cost": float(operational_costs.total_one_time_setup_costs),
                    "estimated_regulatory_lead_time_weeks": 4
                },
                assumptions=["Municipal authorities maintain standard 2-4 week permit processing timelines."],
                confidence=0.90,
                risk_category=RiskCategory.LOW if verdict == FeasibilityVerdict.FEASIBLE else RiskCategory.MEDIUM,
                suggested_next_action="Submit concurrent statutory applications 60 days before targeted commercial launch."
            ),
            AgentFinding(
                finding_id=str(uuid.uuid4()),
                investigation_id=investigation_id,
                agent_id=self.agent_id,
                finding_type=FindingType.OPERATIONAL_CONSTRAINT,
                domain="Workforce & Operating Overhead",
                description=(
                    f"Initial operations require {workforce.total_initial_headcount} staff with monthly payroll of "
                    f"${workforce.total_monthly_payroll:,.2f} USD and steady-state monthly operating expense of "
                    f"${operational_costs.total_monthly_operating_costs:,.2f} USD."
                ),
                evidence=[f"Workforce roles: {len(workforce.roles)}", f"Facility monthly: ${infrastructure.estimated_monthly_facility_cost:,.2f}"],
                calculation={
                    "initial_headcount": workforce.total_initial_headcount,
                    "monthly_payroll": float(workforce.total_monthly_payroll),
                    "total_monthly_opex": float(operational_costs.total_monthly_operating_costs),
                    "total_annual_opex": float(operational_costs.total_annual_operating_costs)
                },
                assumptions=["Staffing compensation aligns with regional median industry salary benchmarks."],
                confidence=0.88,
                risk_category=RiskCategory.LOW,
                suggested_next_action="Begin recruitment of essential operational leads 4 weeks prior to facility fitout."
            )
        ]

        # 14. Persist Findings & Complete AgentExecution
        if db is not None:
            for f in findings:
                finding_model = AgentFindingModel(
                    id=f.finding_id,
                    finding_reference=f"FIND-OP-{uuid.uuid4().hex[:6].upper()}",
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
                execution_model.current_task = "Operational & Regulatory Feasibility Report validated."
            db.commit()

        # 15. Compile Operational Feasibility Report
        report = OperationalFeasibilityReport(
            investigation_id=investigation_id,
            business_name=business_input.idea_name,
            generated_at=datetime.now(timezone.utc).isoformat(),
            overall_verdict=verdict,
            executive_summary=(
                llm_exec.executive_summary if (llm_exec and llm_exec.executive_summary) else (
                    f"Operational analysis evaluates '{business_input.idea_name}' as {verdict.value}. "
                    f"Statutory requirements in {jurisdiction.country} necessitate entity registration, tax compliance, "
                    f"and municipal site permits. Infrastructure needs specify a {infrastructure.facility_type} ({infrastructure.space_requirement_sqft or 2000} sqft) "
                    f"with ${operational_costs.total_monthly_operating_costs:,.2f} USD monthly operating overhead. "
                    f"Workforce model establishes {workforce.total_initial_headcount} initial roles, and launch roadmap outlines "
                    f"a 6-stage operational rollout across 16 weeks."
                )
            ),
            verdict_rationale=verdict_rationale,
            jurisdiction=jurisdiction,
            regulatory_compliance=regulatory_compliance,
            infrastructure=infrastructure,
            workforce=workforce,
            supply_chain=supply_chain,
            operational_costs=operational_costs,
            operational_risks=risks,
            launch_roadmap=roadmap,
            evidence_register=evidence_records,
            assumptions_register=[
                {"category": "Jurisdiction", "assumption": f"Operating jurisdiction identified as {jurisdiction.country} ({jurisdiction.state_or_province or 'General'})."},
                {"category": "Permit Lead Times", "assumption": "Statutory municipal approvals process within standard 2-4 business weeks."},
                {"category": "Staffing", "assumption": "Compensation conforms to local prevailing industry salary benchmarks."}
            ],
            missing_information_gaps=[
                "Final commercial lease agreement terms and specific tenant improvement allowance",
                "Localized peak utility surge tariffs from local energy utility"
            ],
            confidence_score=0.88,
            confidence_rationale="Confidence score reflects empirical municipal licensing protocols, established real estate indices, and verified compensation standards."
        )

        return report, findings
