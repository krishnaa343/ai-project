from decimal import Decimal
from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field
from shared.schemas import RiskCategory


class FeasibilityVerdict(str, Enum):
    FEASIBLE = "FEASIBLE"
    CONDITIONALLY_FEASIBLE = "CONDITIONALLY_FEASIBLE"
    NOT_FEASIBLE = "NOT_FEASIBLE"
    INSUFFICIENT_INFORMATION = "INSUFFICIENT_INFORMATION"


class RequirementStatus(str, Enum):
    MANDATORY = "MANDATORY"
    CONDITIONAL = "CONDITIONAL"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    POTENTIAL_UNVERIFIED = "POTENTIAL_UNVERIFIED"


class EvidenceClassification(str, Enum):
    OFFICIAL_PRIMARY = "OFFICIAL_PRIMARY"
    RELIABLE_SECONDARY = "RELIABLE_SECONDARY"
    INDUSTRY_BENCHMARK = "INDUSTRY_BENCHMARK"
    USER_PROVIDED = "USER_PROVIDED"
    MODEL_INFERENCE = "MODEL_INFERENCE"
    UNVERIFIED = "UNVERIFIED"


class SupplierType(str, Enum):
    PRIMARY = "PRIMARY"
    ALTERNATIVE = "ALTERNATIVE"
    CRITICAL = "CRITICAL"


class JurisdictionClassification(BaseModel):
    country: str
    state_or_province: Optional[str] = None
    city_or_municipality: Optional[str] = None
    is_physical_operation: bool = True
    industry_sector: str
    regulated_activities: List[str] = Field(default_factory=list)
    detected_constraints: List[str] = Field(default_factory=list)


class RegulatoryRequirement(BaseModel):
    requirement_name: str
    regulatory_authority: str
    jurisdiction: str
    applicability: RequirementStatus
    why_applies: str
    eligibility_requirements: List[str] = Field(default_factory=list)
    documents_required: List[str] = Field(default_factory=list)
    application_process: Optional[str] = None
    official_application_url: Optional[str] = None
    official_reference_url: Optional[str] = None
    fees: Optional[str] = None
    validity_and_renewal: Optional[str] = None
    estimated_processing_time: Optional[str] = None
    consequences_of_non_compliance: str
    evidence_source: Optional[str] = None
    confidence_level: float = Field(0.80, ge=0.0, le=1.0)


class InfrastructureRequirement(BaseModel):
    facility_type: str
    space_requirement_sqft: Optional[int] = None
    critical_utilities: List[str] = Field(default_factory=list)
    location_suitability: str
    zoning_classification: str
    logistics_connectivity: str
    constraints: List[str] = Field(default_factory=list)
    estimated_monthly_facility_cost: Decimal = Decimal("0.00")
    confidence: float = Field(0.85, ge=0.0, le=1.0)
    source_reference: Optional[str] = None


class StaffingRole(BaseModel):
    role_title: str
    headcount: int = Field(1, ge=1)
    is_essential: bool = True
    employment_type: str = "Full-time"  # Full-time, Part-time, Contract, Outsourced
    required_skills: List[str] = Field(default_factory=list)
    monthly_salary_per_person: Decimal = Decimal("0.00")
    total_monthly_cost: Decimal = Decimal("0.00")
    total_annual_cost: Decimal = Decimal("0.00")
    confidence: float = Field(0.85, ge=0.0, le=1.0)
    benchmark_source: Optional[str] = None


class WorkforceAssessment(BaseModel):
    roles: List[StaffingRole] = Field(default_factory=list)
    total_initial_headcount: int = 0
    total_monthly_payroll: Decimal = Decimal("0.00")
    total_annual_payroll: Decimal = Decimal("0.00")
    talent_availability_assessment: str
    recruitment_timeline_weeks: int = 4


class SupplierProfile(BaseModel):
    supplier_name: str
    category: str
    supplier_type: SupplierType = SupplierType.PRIMARY
    location_coverage: str  # Local, Regional, National, International
    products_services: List[str] = Field(default_factory=list)
    is_verified: bool = False
    website_or_source: Optional[str] = None
    dependency_risk: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    lead_time_days: Optional[int] = None
    notes: Optional[str] = None


class SupplyChainAssessment(BaseModel):
    suppliers: List[SupplierProfile] = Field(default_factory=list)
    supplier_concentration_risk: str
    import_dependency: bool = False
    key_vulnerabilities: List[str] = Field(default_factory=list)
    mitigation_strategies: List[str] = Field(default_factory=list)


class OperationalCostItem(BaseModel):
    category: str
    description: str
    one_time_cost: Decimal = Decimal("0.00")
    monthly_cost: Decimal = Decimal("0.00")
    annual_cost: Decimal = Decimal("0.00")
    is_fixed: bool = True
    confidence: float = Field(0.85, ge=0.0, le=1.0)
    evidence_basis: Optional[str] = None


class OperationalCostAssessment(BaseModel):
    items: List[OperationalCostItem] = Field(default_factory=list)
    total_one_time_setup_costs: Decimal = Decimal("0.00")
    total_monthly_fixed_costs: Decimal = Decimal("0.00")
    total_monthly_variable_costs: Decimal = Decimal("0.00")
    total_monthly_operating_costs: Decimal = Decimal("0.00")
    total_annual_operating_costs: Decimal = Decimal("0.00")
    missing_cost_information: List[str] = Field(default_factory=list)


class OperationalRiskItem(BaseModel):
    risk_id: str
    risk_name: str
    category: RiskCategory = RiskCategory.MEDIUM
    root_cause: str
    probability: int = Field(3, ge=1, le=5)  # 1-5 scale
    impact: int = Field(3, ge=1, le=5)       # 1-5 scale
    risk_score: int = 9                      # probability * impact (1-25)
    evidence_or_basis: str
    mitigation_strategy: str
    residual_risk_level: str                 # LOW, MEDIUM, HIGH
    recommended_action: str


class LaunchMilestone(BaseModel):
    milestone_id: str
    phase_number: int
    name: str
    description: str
    dependencies: List[str] = Field(default_factory=list)
    responsible_role: str
    estimated_duration_weeks: int
    required_approvals: List[str] = Field(default_factory=list)
    estimated_cost: Decimal = Decimal("0.00")
    completion_criteria: str
    status: str = "PENDING"


class OperationalFeasibilityReport(BaseModel):
    investigation_id: str
    business_name: str
    generated_at: str
    overall_verdict: FeasibilityVerdict
    executive_summary: str
    verdict_rationale: str
    
    jurisdiction: JurisdictionClassification
    regulatory_compliance: List[RegulatoryRequirement] = Field(default_factory=list)
    infrastructure: InfrastructureRequirement
    workforce: WorkforceAssessment
    supply_chain: SupplyChainAssessment
    operational_costs: OperationalCostAssessment
    operational_risks: List[OperationalRiskItem] = Field(default_factory=list)
    launch_roadmap: List[LaunchMilestone] = Field(default_factory=list)
    
    evidence_register: List[Dict[str, Any]] = Field(default_factory=list)
    assumptions_register: List[Dict[str, Any]] = Field(default_factory=list)
    missing_information_gaps: List[str] = Field(default_factory=list)
    confidence_score: float = Field(0.85, ge=0.0, le=1.0)
    confidence_rationale: str
    disclaimer: str = (
        "Disclaimer: This Operational & Regulatory Intelligence assessment is for strategic decision "
        "support and planning purposes only. It does not constitute formal legal, regulatory, or engineering advice. "
        "Statutory compliance, environmental clearances, and operational licenses must be confirmed directly with "
        "the appropriate local regulatory authorities or qualified legal counsel."
    )


class OperationalLLMRequirement(BaseModel):
    requirement_name: str
    regulatory_authority: str
    jurisdiction: str
    is_mandatory: bool = True
    why_applies: str
    estimated_processing_time: str = "2-4 weeks"
    consequences_of_non_compliance: str = "Statutory penalties or operational halt"


class OperationalLLMRole(BaseModel):
    role_title: str
    headcount: int = 1
    employment_type: str = "Full-time"
    monthly_salary_usd: float = 500.0
    required_skills: List[str] = Field(default_factory=list)


class OperationalLLMSupplier(BaseModel):
    category: str
    name: str
    item_or_service: str
    criticality: str = "HIGH"


class OperationalLLMRoadmapMilestone(BaseModel):
    phase_number: int = 1
    name: str
    description: str
    duration_weeks: int = 4
    responsible_role: str = "Project Lead"


class OperationalLLMResult(BaseModel):
    """Structured LLM output for dynamic regulatory, facility, workforce, and supply findings."""
    executive_summary: str = "Operational assessment and regulatory validation."
    operational_complexity: str = "MODERATE"
    facility_type: str = "Commercial Retail"
    facility_sqft: int = 1200
    monthly_rent_usd: float = 1800.0
    location_suitability: str = "High-footfall commercial corridor"
    key_licenses_and_permits: List[OperationalLLMRequirement] = Field(default_factory=list)
    workforce_roles: List[OperationalLLMRole] = Field(default_factory=list)
    key_suppliers: List[OperationalLLMSupplier] = Field(default_factory=list)
    launch_roadmap: List[OperationalLLMRoadmapMilestone] = Field(default_factory=list)

