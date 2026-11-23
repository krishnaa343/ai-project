from decimal import Decimal
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from shared.schemas import RiskCategory


class CapexItem(BaseModel):
    category: str
    description: str
    amount: Decimal = Field(..., ge=Decimal("0.0"))
    currency: str = "USD"
    evidence_reference: Optional[str] = None


class CapexBreakdown(BaseModel):
    items: List[CapexItem] = Field(default_factory=list)
    equipment: Decimal = Decimal("0.0")
    infrastructure_fitout: Decimal = Decimal("0.0")
    technology_licenses: Decimal = Decimal("0.0")
    initial_inventory: Decimal = Decimal("0.0")
    contingency_reserve: Decimal = Decimal("0.0")
    total_capex: Decimal = Decimal("0.0")
    currency: str = "USD"


class OpexCategoryItem(BaseModel):
    category: str
    monthly_amount: Decimal = Field(..., ge=Decimal("0.0"))
    annual_amount: Decimal = Field(..., ge=Decimal("0.0"))
    is_fixed: bool = True
    evidence_reference: Optional[str] = None


class OpexBreakdown(BaseModel):
    items: List[OpexCategoryItem] = Field(default_factory=list)
    monthly_rent: Decimal = Decimal("0.0")
    monthly_payroll: Decimal = Decimal("0.0")
    monthly_marketing: Decimal = Decimal("0.0")
    monthly_utilities: Decimal = Decimal("0.0")
    monthly_software_admin: Decimal = Decimal("0.0")
    total_monthly_opex: Decimal = Decimal("0.0")
    total_annual_opex: Decimal = Decimal("0.0")
    currency: str = "USD"


class RevenueProjectionScenario(BaseModel):
    scenario_name: str  # CONSERVATIVE | BASE | OPTIMISTIC
    selling_price_per_unit: Decimal
    monthly_units_or_subscribers: int
    annual_revenue: Decimal
    gross_margin_percentage: float
    annual_gross_profit: Decimal
    currency: str = "USD"


class BreakEvenAnalysis(BaseModel):
    contribution_margin_per_unit: Decimal
    contribution_margin_ratio: float
    monthly_fixed_costs: Decimal
    break_even_units_monthly: Optional[int] = None
    break_even_revenue_monthly: Optional[Decimal] = None
    break_even_achievable: bool = True
    status_explanation: str


class InvestmentReturnMetrics(BaseModel):
    net_present_value: Decimal
    discount_rate_annual: float = 0.10
    internal_rate_of_return: Optional[float] = None
    payback_period_months: Optional[float] = None
    roi_three_year_percentage: float
    total_three_year_net_profit: Decimal
    minimum_cash_balance: Decimal
    working_capital_buffer_needed: Decimal
    currency: str = "USD"


class SensitivityVariableResult(BaseModel):
    variable_name: str
    baseline_value: str
    tested_variations: Dict[str, Decimal]  # e.g. {"-20%": Decimal(...), "+20%": Decimal(...)}
    impact_magnitude: str  # LOW | MODERATE | HIGH | CRITICAL


class MonteCarloSimulationResult(BaseModel):
    simulation_runs: int = 1000
    p10_npv: Decimal
    p50_npv: Decimal  # Median
    p90_npv: Decimal
    probability_of_loss: float  # e.g. 0.12 (12%)
    reproducible_seed: int = 42
    confidence_assessment: str


class FinancialAssumptionItem(BaseModel):
    assumption_id: str
    name: str
    value: str
    period: str
    origin: str  # USER_INPUT | AGENT_1_MARKET | AGENT_2_COMPETITOR | BENCHMARK_MODEL
    evidence_reference: Optional[str] = None
    confidence: float = 0.85
    explanation: str


class FinancialFeasibilityReport(BaseModel):
    """Final Deliverable: Comprehensive Financial Feasibility & Investment Report."""
    investigation_id: str
    business_name: str
    generated_at: str
    executive_summary: str
    overall_financial_viability_verdict: str  # VIABLE | CONDITIONAL | HIGH_RISK | UNFEASIBLE
    capital_adequacy_assessment: str
    
    capex: CapexBreakdown
    opex: OpexBreakdown
    revenue_scenarios: Dict[str, RevenueProjectionScenario]
    break_even: BreakEvenAnalysis
    returns: InvestmentReturnMetrics
    sensitivity_analysis: List[SensitivityVariableResult]
    monte_carlo: Optional[MonteCarloSimulationResult] = None
    
    assumptions_register: List[FinancialAssumptionItem] = Field(default_factory=list)
    evidence_register: List[Dict[str, Any]] = Field(default_factory=list)
    confidence_rationale: str
