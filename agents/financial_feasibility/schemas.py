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


class FinancialLLMResult(BaseModel):
    """Structured LLM output for dynamic, grounded financial parameters."""
    equipment_capex: float = Field(default=15000.0, description="Estimated equipment, hardware or machinery cost in USD")
    fitout_capex: float = Field(default=8000.0, description="Estimated facility fitout, renovation or site preparation cost in USD")
    licenses_capex: float = Field(default=2000.0, description="Estimated initial statutory licenses, legal permits and registration in USD")
    inventory_capex: float = Field(default=5000.0, description="Estimated initial stock, inventory, supplies, or raw material in USD")
    monthly_rent: float = Field(default=1800.0, description="Realistic monthly facility lease or space cost in USD based on location")
    monthly_payroll: float = Field(default=3500.0, description="Realistic total monthly payroll in USD for core operational team")
    monthly_marketing: float = Field(default=800.0, description="Realistic monthly customer acquisition and marketing budget in USD")
    monthly_utilities: float = Field(default=500.0, description="Realistic monthly utilities, maintenance and overhead in USD")
    monthly_software: float = Field(default=300.0, description="Realistic monthly software, SaaS and cloud infrastructure cost in USD")
    selling_price_per_unit: float = Field(default=25.0, description="Benchmark selling price or average order value per unit/transaction in USD")
    estimated_monthly_volume: int = Field(default=800, description="Realistic monthly transaction volume or active paying customers at scale")
    cogs_percentage: float = Field(default=0.35, description="Cost of goods sold / variable cost as a decimal percentage, e.g. 0.35 for 35%")
    executive_summary: str = Field(default="Comprehensive financial feasibility evaluation based on live market parameters.", description="Executive financial narrative")
    capital_adequacy_assessment: str = Field(default="Capital adequacy evaluated against upfront capex and initial working runway.", description="Detailed capital adequacy assessment")
