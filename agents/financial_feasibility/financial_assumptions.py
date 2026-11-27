from decimal import Decimal
from typing import List, Dict, Any, Optional
from shared.schemas import BusinessInput, BusinessScale, AgentFinding, FindingType
from agents.financial_feasibility.schemas import FinancialAssumptionItem


class FinancialAssumptionsBuilder:
    """
    Constructs defensible, documented financial parameters for venture analysis.
    Distinguishes user inputs, Agent 1 market sizing, Agent 2 pricing, and industry benchmarks.
    """

    @staticmethod
    def build_assumptions(
        business_input: BusinessInput,
        agent_1_findings: Optional[List[AgentFinding]] = None,
        agent_2_findings: Optional[List[AgentFinding]] = None
    ) -> tuple[Dict[str, Any], List[FinancialAssumptionItem]]:
        budget = Decimal(str(business_input.available_investment))
        cat = business_input.business_category
        loc = business_input.target_location
        name_lower = business_input.idea_name.lower()
        cat_lower = cat.lower()

        is_coffee_or_cafe = any(k in name_lower or k in cat_lower for k in ["coffee", "cafe", "café", "brew", "beverage", "bakery", "restaurant"])

        # 1. Derive Unit Selling Price: Check Agent 2 competitor pricing findings first
        default_price = Decimal("5.50") if is_coffee_or_cafe else Decimal("2400.00")
        selling_price = default_price
        price_origin = "BENCHMARK_MODEL"
        if agent_2_findings:
            for f in agent_2_findings:
                if f.calculation and "p50" in f.calculation:
                    selling_price = Decimal(str(f.calculation["p50"]))
                    price_origin = "AGENT_2_COMPETITOR"
                    break

        # 2. Derive Monthly Volume: Check Agent 1 SOM market sizing findings
        default_volume = 2500 if is_coffee_or_cafe else 30
        monthly_volume = default_volume
        volume_origin = "BENCHMARK_MODEL"
        if agent_1_findings:
            for f in agent_1_findings:
                if f.calculation and "som" in f.calculation:
                    annual_som = Decimal(str(f.calculation["som"]))
                    if selling_price > Decimal("0.0"):
                        annual_units = int(annual_som / selling_price)
                        monthly_volume = max(5, int(annual_units / 12))
                        volume_origin = "AGENT_1_MARKET"
                    break

        # 3. Allocation of initial budget into CAPEX components
        allocated_capex = (budget * Decimal("0.60")).quantize(Decimal("0.01"))
        if is_coffee_or_cafe:
            equipment = (allocated_capex * Decimal("0.45")).quantize(Decimal("0.01"))
            fitout = (allocated_capex * Decimal("0.30")).quantize(Decimal("0.01"))
            licenses = (allocated_capex * Decimal("0.10")).quantize(Decimal("0.01"))
            inventory = (allocated_capex * Decimal("0.15")).quantize(Decimal("0.01"))
        else:
            equipment = (allocated_capex * Decimal("0.45")).quantize(Decimal("0.01"))
            fitout = (allocated_capex * Decimal("0.30")).quantize(Decimal("0.01"))
            licenses = (allocated_capex * Decimal("0.15")).quantize(Decimal("0.01"))
            inventory = (allocated_capex * Decimal("0.05")).quantize(Decimal("0.01"))

        # 4. Monthly OPEX estimations aligned with business category and scale
        if business_input.expected_scale == BusinessScale.MICRO:
            monthly_rent = Decimal("1000.00")
            monthly_payroll = Decimal("3000.00")
            monthly_marketing = Decimal("500.00")
            monthly_utilities = Decimal("400.00")
            monthly_software = Decimal("150.00")
            cogs_pct = Decimal("0.30") if is_coffee_or_cafe else Decimal("0.25")
        elif is_coffee_or_cafe:
            monthly_rent = Decimal("1800.00")
            monthly_payroll = Decimal("2600.00")
            monthly_marketing = Decimal("500.00")
            monthly_utilities = Decimal("600.00")
            monthly_software = Decimal("150.00")
            cogs_pct = Decimal("0.30")
        else:
            monthly_rent = Decimal("2500.00")
            monthly_payroll = Decimal("6000.00")
            monthly_marketing = Decimal("1500.00")
            monthly_utilities = Decimal("500.00")
            monthly_software = Decimal("800.00")
            cogs_pct = Decimal("0.25")

        params = {
            "equipment": equipment,
            "fitout": fitout,
            "licenses": licenses,
            "inventory": inventory,
            "contingency_rate": Decimal("0.05"),
            "monthly_rent": monthly_rent,
            "monthly_payroll": monthly_payroll,
            "monthly_marketing": monthly_marketing,
            "monthly_utilities": monthly_utilities,
            "monthly_software": monthly_software,
            "selling_price": selling_price,
            "monthly_volume": monthly_volume,
            "cogs_percentage": cogs_pct,
            "variable_cost_per_unit": (selling_price * cogs_pct).quantize(Decimal("0.01")),
            "discount_rate": 0.10,
        }

        assumptions_register = [
            FinancialAssumptionItem(
                assumption_id="fa-1",
                name="Total Available Capital",
                value=f"${budget:,.2f} USD",
                period="Initial Startup",
                origin="USER_INPUT",
                confidence=1.0,
                explanation="Directly supplied by user in venture proposal."
            ),
            FinancialAssumptionItem(
                assumption_id="fa-2",
                name="Unit Selling Price",
                value=f"${selling_price:,.2f} USD",
                period="Per customer / subscription annual",
                origin=price_origin,
                confidence=0.88 if price_origin == "AGENT_2_COMPETITOR" else 0.80,
                explanation="Grounded in competitor pricing distribution median (Agent 2) or standard SaaS benchmark."
            ),
            FinancialAssumptionItem(
                assumption_id="fa-3",
                name="Target Monthly Sales Volume / Subscribers",
                value=f"{monthly_volume} units/mo",
                period="Year 1 steady state",
                origin=volume_origin,
                confidence=0.85 if volume_origin == "AGENT_1_MARKET" else 0.75,
                explanation="Calculated from Agent 1 Serviceable Obtainable Market (SOM) run-rate."
            ),
            FinancialAssumptionItem(
                assumption_id="fa-4",
                name="Capital Allocation Ratio",
                value="60% CAPEX / 40% Operational Buffer",
                period="Initial Deployment",
                origin="BENCHMARK_MODEL",
                confidence=0.90,
                explanation="Prudent liquidity management preserving 40% cash buffer for early-stage runway."
            ),
        ]

        return params, assumptions_register
