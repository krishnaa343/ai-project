from decimal import Decimal
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from shared.schemas import RiskCategory


class IndustryProfile(BaseModel):
    """Stage 1: Industry and domain categorization profile."""
    primary_industry: str
    sub_industry: str
    business_model: str
    product_category: str
    target_geography: str
    key_industry_keywords: List[str] = Field(default_factory=list)


class CustomerSegment(BaseModel):
    """Stage 4: Detailed customer persona and segment profile."""
    segment_name: str
    description: str
    geographic_characteristics: str
    core_needs: List[str] = Field(default_factory=list)
    pain_points: List[str] = Field(default_factory=list)
    purchasing_motivation: str
    price_sensitivity: str = "MEDIUM"  # LOW | MEDIUM | HIGH | UNKNOWN
    willingness_to_adopt: str = "MEDIUM"
    evidence_citations: List[str] = Field(default_factory=list)


class DemandAnalysis(BaseModel):
    """Stage 5: Qualitative and quantitative demand indicators."""
    demand_level: str  # STRONG | MODERATE | EMERGING | WEAK | UNCERTAIN
    demand_drivers: List[str] = Field(default_factory=list)
    demand_barriers: List[str] = Field(default_factory=list)
    seasonality_factors: Optional[str] = None
    direct_evidence: List[str] = Field(default_factory=list)
    demand_uncertainties: List[str] = Field(default_factory=list)


class MarketTrendItem(BaseModel):
    """Stage 6: Industry, technological, or consumer trend."""
    trend_title: str
    trend_type: str  # TECHNOLOGY | CONSUMER | ECONOMIC | REGULATORY_MARKET
    description: str
    strategic_impact: str
    confidence_level: float = Field(default=0.8, ge=0.0, le=1.0)
    supporting_evidence: List[str] = Field(default_factory=list)


class GeographicAnalysis(BaseModel):
    """Stage 7: Target market geography and localization assessment."""
    target_region: str
    market_accessibility: str
    regional_characteristics: str
    local_demand_concentration: str
    geographic_limitations: List[str] = Field(default_factory=list)


class MarketSizingScenario(BaseModel):
    """Calculated sizing metric for low, base, and high scenarios."""
    value: Decimal
    currency: str = "USD"
    timeframe: str = "ANNUAL"
    methodology: str
    formula: str
    input_parameters: Dict[str, Any]
    assumptions: List[str]
    confidence: float
    limitations: str


class MarketSizeAssessment(BaseModel):
    """Stage 8: Comprehensive deterministic TAM, SAM, and SOM sizing."""
    tam: MarketSizingScenario
    sam: MarketSizingScenario
    som: MarketSizingScenario
    sizing_summary: str


class MarketOpportunityItem(BaseModel):
    title: str
    description: str
    target_segment: str
    potential_impact: str  # HIGH | MEDIUM | LOW
    confidence: float = 0.8
    supporting_evidence: List[str] = Field(default_factory=list)


class MarketRiskItem(BaseModel):
    title: str
    description: str
    risk_category: RiskCategory = RiskCategory.MEDIUM
    mitigation_suggestion: Optional[str] = None
    confidence: float = 0.8
    supporting_evidence: List[str] = Field(default_factory=list)


class MarketOpportunityReport(BaseModel):
    """Final Deliverable: Comprehensive evidence-backed Market Opportunity Report."""
    investigation_id: str
    business_name: str
    generated_at: str
    executive_summary: str
    overall_opportunity_score: float = Field(..., ge=0.0, le=1.0)
    recommendation_summary: str
    
    industry_profile: IndustryProfile
    market_sizing: MarketSizeAssessment
    customer_segments: List[CustomerSegment]
    demand_analysis: DemandAnalysis
    market_trends: List[MarketTrendItem]
    geographic_analysis: GeographicAnalysis
    market_opportunities: List[MarketOpportunityItem]
    market_risks: List[MarketRiskItem]
    
    assumptions_register: List[str]
    evidence_register: List[Dict[str, Any]]
    confidence_rationale: str


class MarketLLMSegment(BaseModel):
    segment_name: str
    description: str
    geographic_characteristics: str = ""
    core_needs: List[str] = Field(default_factory=list)
    pain_points: List[str] = Field(default_factory=list)
    purchasing_motivation: str = ""
    price_sensitivity: str = "MEDIUM"
    willingness_to_adopt: str = "HIGH"


class MarketLLMTrend(BaseModel):
    trend_title: str
    trend_type: str = "CONSUMER"
    description: str
    strategic_impact: str = ""
    supporting_evidence: List[str] = Field(default_factory=list)


class MarketLLMResult(BaseModel):
    executive_summary: str = "Comprehensive market assessment."
    overall_opportunity_score: float = Field(default=0.82, ge=0.0, le=1.0)
    recommendation_summary: str = "Target primary early adopters."
    customer_segments: List[MarketLLMSegment] = Field(default_factory=list)
    demand_level: str = "MODERATE"
    demand_drivers: List[str] = Field(default_factory=list)
    demand_barriers: List[str] = Field(default_factory=list)
    market_trends: List[MarketLLMTrend] = Field(default_factory=list)
    geographic_analysis_summary: str = "Geographic feasibility validated."
    estimated_total_customers: int = 25000
    annual_spend_per_customer: float = 2400.0
    serviceable_geographic_pct: float = 0.25
    obtainable_share_pct: float = 0.05
    opportunities: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    confidence_rationale: str = "Derived from real-time web research."
