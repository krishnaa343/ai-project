from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from shared.schemas import RiskCategory


class CompetitorType(str, Enum):
    DIRECT = "DIRECT"
    INDIRECT = "INDIRECT"
    SUBSTITUTE = "SUBSTITUTE"
    EMERGING = "EMERGING"


class OfferingItem(BaseModel):
    name: str
    category: str = "general"
    price: float = Field(ge=0.0)
    currency: str = "USD"
    description: Optional[str] = None
    evidence_url: Optional[str] = None


class PriceRange(BaseModel):
    min_price: float = Field(ge=0.0)
    max_price: float = Field(ge=0.0)
    typical_price: float = Field(ge=0.0)
    currency: str = "USD"


class PriceDistribution(BaseModel):
    """Statistical distribution of observed competitor price points."""
    min: float
    p10: float
    p50: float  # Median
    p90: float
    max: float
    mean: float
    std: float
    currency: str = "USD"
    sample_count: int
    confidence: float = 0.85


class CompetitorProfile(BaseModel):
    competitor_id: str
    name: str
    competitor_type: CompetitorType = CompetitorType.DIRECT
    website: Optional[str] = None
    location: str
    price_range: Optional[PriceRange] = None
    offerings: List[OfferingItem] = Field(default_factory=list)
    key_features: List[str] = Field(default_factory=list)
    rating: Optional[float] = Field(default=None, ge=1.0, le=5.0)
    review_count: Optional[int] = Field(default=None, ge=0)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    market_positioning: str = "Mid-Market"  # Budget | Mid-Market | Premium | Enterprise
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


class ProductComparisonMatrix(BaseModel):
    dimensions: List[str] = Field(default_factory=list)
    competitor_evaluations: Dict[str, Dict[str, str]] = Field(default_factory=dict)
    venture_differentiation: Dict[str, str] = Field(default_factory=dict)


class SWOTAnalysis(BaseModel):
    strengths: List[Dict[str, Any]] = Field(default_factory=list)
    weaknesses: List[Dict[str, Any]] = Field(default_factory=list)
    opportunities: List[Dict[str, Any]] = Field(default_factory=list)
    threats: List[Dict[str, Any]] = Field(default_factory=list)


class MarketGap(BaseModel):
    gap_id: str
    title: str
    description: str
    affected_customer_segment: str
    competitors_examined: List[str] = Field(default_factory=list)
    business_opportunity: str
    confidence: float = 0.8


class DifferentiationStrategy(BaseModel):
    strategy_id: str
    title: str
    description: str
    competitive_gap_addressed: str
    target_customer: str
    expected_benefit: str
    implementation_complexity: str = "MEDIUM"  # LOW | MEDIUM | HIGH
    key_risks: List[str] = Field(default_factory=list)
    confidence: float = 0.85


class CompetitiveLandscape(BaseModel):
    competitor_density: str  # LOW | MODERATE | HIGH | SATURATED
    entry_barriers: str      # LOW | MODERATE | HIGH
    price_distribution: PriceDistribution
    summary: str


class CompetitiveIntelligenceReport(BaseModel):
    """Final Deliverable: Comprehensive Evidence-Backed Competitive Intelligence Report."""
    investigation_id: str
    business_name: str
    generated_at: str
    executive_summary: str
    overall_competitive_threat_level: RiskCategory = RiskCategory.MEDIUM
    strategic_verdict: str
    
    competitors: List[CompetitorProfile] = Field(default_factory=list)
    comparison_matrix: ProductComparisonMatrix
    competitive_landscape: CompetitiveLandscape
    swot_analysis: SWOTAnalysis
    market_gaps: List[MarketGap] = Field(default_factory=list)
    differentiation_strategies: List[DifferentiationStrategy] = Field(default_factory=list)
    
    evidence_register: List[Dict[str, Any]] = Field(default_factory=list)
    assumptions_register: List[str] = Field(default_factory=list)
    confidence_rationale: str
