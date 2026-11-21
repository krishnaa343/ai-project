from decimal import Decimal
from typing import Dict, Any, List
from agents.market_intelligence.schemas import MarketSizingScenario


class MarketSizingEngine:
    """
    Deterministic TAM, SAM, and SOM Market Sizing Engine.
    Executes precise arithmetic without LLM math hallucinations.
    Uses Python Decimal to prevent floating-point inaccuracies.
    """

    @staticmethod
    def calculate_tam_bottom_up(
        total_potential_customers: int,
        annual_revenue_per_customer: Decimal,
        currency: str = "USD",
        confidence: float = 0.85,
        assumptions: List[str] | None = None
    ) -> MarketSizingScenario:
        """
        TAM Bottom-Up Formula:
        TAM = Total Relevant Potential Customers * Annual Revenue Per Customer
        """
        cust_count = Decimal(str(max(0, total_potential_customers)))
        arpu = Decimal(str(max(0, annual_revenue_per_customer)))
        tam_val = (cust_count * arpu).quantize(Decimal("0.01"))

        return MarketSizingScenario(
            value=tam_val,
            currency=currency,
            timeframe="ANNUAL",
            methodology="Bottom-up unit economic customer aggregation",
            formula="TAM = Total Potential Customers * Annual Revenue Per Customer",
            input_parameters={
                "total_potential_customers": int(cust_count),
                "annual_revenue_per_customer": float(arpu)
            },
            assumptions=assumptions or ["All potential market participants could theoretically purchase."],
            confidence=confidence,
            limitations="Assumes full geographic and market awareness across maximum potential customer base."
        )

    @staticmethod
    def calculate_sam(
        tam_value: Decimal,
        geographic_serviceable_percentage: Decimal,
        channel_reach_percentage: Decimal,
        currency: str = "USD",
        confidence: float = 0.80,
        assumptions: List[str] | None = None
    ) -> MarketSizingScenario:
        """
        SAM Formula:
        SAM = TAM * Geographic Accessibility % * Business Delivery Channel Reach %
        """
        geo_pct = max(Decimal("0.0"), min(Decimal("1.0"), geographic_serviceable_percentage))
        channel_pct = max(Decimal("0.0"), min(Decimal("1.0"), channel_reach_percentage))
        
        sam_val = (tam_value * geo_pct * channel_pct).quantize(Decimal("0.01"))

        return MarketSizingScenario(
            value=sam_val,
            currency=currency,
            timeframe="ANNUAL",
            methodology="Target geographic and delivery model filtration of TAM",
            formula="SAM = TAM * Geographic Reach % * Channel Reach %",
            input_parameters={
                "tam_basis": float(tam_value),
                "geographic_reach_percentage": float(geo_pct),
                "channel_reach_percentage": float(channel_pct)
            },
            assumptions=assumptions or ["Only customers in serviceable target territory and distribution channel are reachable."],
            confidence=confidence,
            limitations="Constrained by initial regional footprint and sales channel boundaries."
        )

    @staticmethod
    def calculate_som(
        sam_value: Decimal,
        realistic_market_share_percentage: Decimal,
        timeframe_years: int = 1,
        currency: str = "USD",
        confidence: float = 0.75,
        assumptions: List[str] | None = None
    ) -> MarketSizingScenario:
        """
        SOM Formula:
        SOM = SAM * Realistic Obtainable Market Share %
        """
        share_pct = max(Decimal("0.0"), min(Decimal("1.0"), realistic_market_share_percentage))
        som_val = (sam_value * share_pct).quantize(Decimal("0.01"))

        return MarketSizingScenario(
            value=som_val,
            currency=currency,
            timeframe=f"ANNUAL (Year {timeframe_years} target)",
            methodology="Target market penetration and sales capacity estimation",
            formula="SOM = SAM * Obtainable Market Share %",
            input_parameters={
                "sam_basis": float(sam_value),
                "market_share_percentage": float(share_pct),
                "target_year": timeframe_years
            },
            assumptions=assumptions or [f"Reflects expected penetration in Year {timeframe_years} considering competition."],
            confidence=confidence,
            limitations="Assumes execution on planned capital budget, marketing capacity, and operational bandwidth."
        )

    @staticmethod
    def generate_scenarios(
        base_tam: Decimal,
        base_sam: Decimal,
        base_som: Decimal
    ) -> Dict[str, Dict[str, Decimal]]:
        """Generates low (-30%), base, and high (+30%) sensitivity scenarios."""
        return {
            "low": {
                "tam": (base_tam * Decimal("0.70")).quantize(Decimal("0.01")),
                "sam": (base_sam * Decimal("0.70")).quantize(Decimal("0.01")),
                "som": (base_som * Decimal("0.60")).quantize(Decimal("0.01")),
            },
            "base": {
                "tam": base_tam,
                "sam": base_sam,
                "som": base_som,
            },
            "high": {
                "tam": (base_tam * Decimal("1.30")).quantize(Decimal("0.01")),
                "sam": (base_sam * Decimal("1.30")).quantize(Decimal("0.01")),
                "som": (base_som * Decimal("1.40")).quantize(Decimal("0.01")),
            }
        }
