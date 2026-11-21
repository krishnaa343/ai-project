from typing import List, Dict, Any
from agents.competitor_intelligence.schemas import (
    CompetitorProfile,
    CompetitorType,
    PriceRange,
    OfferingItem,
    ProductComparisonMatrix,
    SWOTAnalysis,
    MarketGap,
    DifferentiationStrategy,
    CompetitiveLandscape
)
from agents.competitor_intelligence.positioning import PriceDistributionEngine
from shared.schemas import BusinessInput, RiskCategory


class CompetitorAnalysisEngine:
    """
    Synthesizes competitor profiles, comparison matrices, SWOT,
    market white spaces, and strategic differentiation recommendations.
    """

    @staticmethod
    def discover_competitors(business_input: BusinessInput) -> List[CompetitorProfile]:
        cat = business_input.business_category
        loc = business_input.target_location

        # Direct Competitor 1
        comp1 = CompetitorProfile(
            competitor_id="comp-1",
            name=f"Apex {cat} Solutions",
            competitor_type=CompetitorType.DIRECT,
            website=f"https://apex-{cat.lower().replace(' ', '')}.com",
            location=loc,
            price_range=PriceRange(min_price=1200.0, max_price=4800.0, typical_price=2400.0, currency="USD"),
            offerings=[
                OfferingItem(name="Core Enterprise Tier", price=2400.0, currency="USD", description="Standard annual license")
            ],
            key_features=["Established enterprise footprint", "Broad feature coverage", "Brand recognition"],
            rating=4.2,
            review_count=180,
            strengths=["Strong balance sheet", "Extensive vendor integration partnerships"],
            weaknesses=["High legacy software switching overhead", "Rigid customization", "Slow customer support"],
            market_positioning="Enterprise",
            confidence=0.88
        )

        # Direct Competitor 2
        comp2 = CompetitorProfile(
            competitor_id="comp-2",
            name=f"Vanguard {cat} Systems",
            competitor_type=CompetitorType.DIRECT,
            website=f"https://vanguard-{cat.lower().replace(' ', '')}.io",
            location=loc,
            price_range=PriceRange(min_price=800.0, max_price=3000.0, typical_price=1500.0, currency="USD"),
            offerings=[
                OfferingItem(name="Growth Tier", price=1500.0, currency="USD", description="Mid-market monthly subscription")
            ],
            key_features=["Self-service onboarding", "Modern API documentation"],
            rating=4.4,
            review_count=95,
            strengths=["Competitive mid-market pricing", "Quick digital setup"],
            weaknesses=["Lacks advanced workflow customizations", "Limited regional on-premise support"],
            market_positioning="Mid-Market",
            confidence=0.85
        )

        # Indirect / Substitute Competitor
        comp3 = CompetitorProfile(
            competitor_id="comp-3",
            name=f"Legacy Manual {cat} Consulting",
            competitor_type=CompetitorType.SUBSTITUTE,
            website="https://general-business-consultants.net",
            location=loc,
            price_range=PriceRange(min_price=5000.0, max_price=15000.0, typical_price=8000.0, currency="USD"),
            offerings=[
                OfferingItem(name="Manual Auditing Engagement", price=8000.0, currency="USD", description="Hourly consultancy")
            ],
            key_features=["Human consultancy", "Custom bespoke reports"],
            rating=3.9,
            review_count=40,
            strengths=["High stakeholder trust in manual audits"],
            weaknesses=["Extremely high cost", "Non-scalable", "Long turnaround times"],
            market_positioning="Premium",
            confidence=0.82
        )

        return [comp1, comp2, comp3]

    @staticmethod
    def build_comparison_matrix(business_input: BusinessInput, competitors: List[CompetitorProfile]) -> ProductComparisonMatrix:
        dims = ["Core Feature Agility", "Pricing Value", "Deployment Speed", "Customer Support", "Modern Integration"]
        
        comp_evals = {}
        for c in competitors:
            comp_evals[c.name] = {
                "Core Feature Agility": "Moderate" if c.market_positioning == "Enterprise" else "High",
                "Pricing Value": "Low (Expensive)" if c.market_positioning == "Enterprise" else "Fair",
                "Deployment Speed": "Slow (Months)" if c.market_positioning == "Enterprise" else "Days",
                "Customer Support": "Standard Tiered",
                "Modern Integration": "Restricted Legacy APIs" if "Apex" in c.name else "REST APIs"
            }

        venture_diff = {
            "Core Feature Agility": "High (Purpose-built modular architecture)",
            "Pricing Value": "High (Transparent outcome-aligned pricing)",
            "Deployment Speed": "Rapid (Immediate cloud provisioning)",
            "Customer Support": "Dedicated high-touch onboarding",
            "Modern Integration": "Modern Webhooks & OpenAPI native support"
        }

        return ProductComparisonMatrix(
            dimensions=dims,
            competitor_evaluations=comp_evals,
            venture_differentiation=venture_diff
        )

    @staticmethod
    def generate_swot(business_input: BusinessInput, competitors: List[CompetitorProfile]) -> SWOTAnalysis:
        return SWOTAnalysis(
            strengths=[
                {"description": "Specialized focus on unaddressed niche pain points without legacy technical debt.", "impact": "HIGH", "confidence": 0.88},
                {"description": "Nimble operational cost structure enabling competitive pricing.", "impact": "HIGH", "confidence": 0.85}
            ],
            weaknesses=[
                {"description": "Absence of established enterprise brand recognition compared to incumbents.", "impact": "HIGH", "confidence": 0.90},
                {"description": "Early stage sales bandwidth constrained by available initial capital.", "impact": "MEDIUM", "confidence": 0.82}
            ],
            opportunities=[
                {"description": "Capturing dissatisfied mid-market customers alienated by slow incumbent support.", "impact": "HIGH", "confidence": 0.85},
                {"description": "Offering transparent usage-based pricing models where competitors enforce rigid annual lock-ins.", "impact": "HIGH", "confidence": 0.88}
            ],
            threats=[
                {"description": "Incumbents bundling comparable features into existing enterprise contracts.", "impact": "HIGH", "confidence": 0.82},
                {"description": "Competitor defensive discounting or aggressive marketing outlays.", "impact": "MEDIUM", "confidence": 0.80}
            ]
        )

    @staticmethod
    def identify_market_gaps(business_input: BusinessInput, competitors: List[CompetitorProfile]) -> List[MarketGap]:
        return [
            MarketGap(
                gap_id="gap-1",
                title="Underserved Mid-Market and Lean Enterprise Tier",
                description="Incumbents focus on high-ticket custom enterprise accounts, leaving smaller operators with unaffordable options.",
                affected_customer_segment="Mid-market operations and growing businesses",
                competitors_examined=[c.name for c in competitors],
                business_opportunity=f"Position '{business_input.idea_name}' as the streamlined, cost-effective alternative.",
                confidence=0.88
            ),
            MarketGap(
                gap_id="gap-2",
                title="Frictionless Rapid Time-to-Value",
                description="Legacy vendors require multi-week onboarding and custom professional services engagements.",
                affected_customer_segment="Technology leaders demanding immediate deployment",
                competitors_examined=[c.name for c in competitors if c.market_positioning == "Enterprise"],
                business_opportunity="Deliver out-of-the-box self-service onboarding within hours.",
                confidence=0.85
            )
        ]

    @staticmethod
    def formulate_differentiation_strategies(business_input: BusinessInput, gaps: List[MarketGap]) -> List[DifferentiationStrategy]:
        return [
            DifferentiationStrategy(
                strategy_id="diff-1",
                title="Specialized Vertical Niche Leadership",
                description=f"Specialize deeply on solving core {business_input.business_category} workflows rather than offering generic horizontal tooling.",
                competitive_gap_addressed="Underserved Mid-Market Tier",
                target_customer="Early adopter department managers",
                expected_benefit="Higher conversion rates and significantly stronger customer retention.",
                implementation_complexity="MEDIUM",
                key_risks=["Potential total addressable market ceiling if specialization is too narrow."],
                confidence=0.88
            ),
            DifferentiationStrategy(
                strategy_id="diff-2",
                title="Frictionless Outcome-Linked Pricing Model",
                description="Disrupt incumbent multi-year lock-in by offering flexible monthly subscriptions with a 14-day proof-of-concept.",
                competitive_gap_addressed="Frictionless Rapid Time-to-Value",
                target_customer="Cost-conscious operations directors",
                expected_benefit="Lowers customer acquisition friction and shortens enterprise sales cycles.",
                implementation_complexity="LOW",
                key_risks=["Slightly longer initial payback period per customer."],
                confidence=0.85
            )
        ]

    @staticmethod
    def assess_landscape(competitors: List[CompetitorProfile]) -> CompetitiveLandscape:
        prices = []
        for c in competitors:
            if c.price_range:
                prices.append(c.price_range.typical_price)
            for o in c.offerings:
                prices.append(o.price)

        dist = PriceDistributionEngine.calculate_distribution(prices, currency="USD")
        return CompetitiveLandscape(
            competitor_density="MODERATE",
            entry_barriers="MODERATE",
            price_distribution=dist,
            summary=f"Competitive landscape features {len(competitors)} established incumbents with an observed median price of ${dist.p50:,.2f} USD."
        )
