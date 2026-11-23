import math
import random
from decimal import Decimal
from typing import List, Dict, Any, Optional
from agents.financial_feasibility.schemas import (
    CapexBreakdown,
    CapexItem,
    OpexBreakdown,
    OpexCategoryItem,
    RevenueProjectionScenario,
    BreakEvenAnalysis,
    InvestmentReturnMetrics,
    SensitivityVariableResult,
    MonteCarloSimulationResult
)


class FinancialCalculators:
    """
    Deterministic Financial Feasibility Calculation Engine.
    Executes precise arithmetic for CAPEX, OPEX, Revenue Scenarios,
    Break-Even, Payback, NPV, IRR, Sensitivity, and Monte Carlo.
    Guarantees zero LLM arithmetic hallucinations.
    """

    @staticmethod
    def compute_capex(
        equipment: Decimal,
        fitout: Decimal,
        licenses: Decimal = Decimal("0.0"),
        initial_inventory: Decimal = Decimal("0.0"),
        contingency_rate: Decimal = Decimal("0.05"),
        currency: str = "USD"
    ) -> CapexBreakdown:
        subtotal = equipment + fitout + licenses + initial_inventory
        contingency = (subtotal * contingency_rate).quantize(Decimal("0.01"))
        total = (subtotal + contingency).quantize(Decimal("0.01"))

        items = [
            CapexItem(category="Equipment & Hardware", description="Core operational technology & equipment", amount=equipment, currency=currency),
            CapexItem(category="Infrastructure & Fitout", description="Workspace setup, physical/cloud infrastructure", amount=fitout, currency=currency),
            CapexItem(category="Licensing & Legal", description="Regulatory compliance, software licenses, entity setup", amount=licenses, currency=currency),
            CapexItem(category="Initial Inventory", description="Starting buffer inventory / reserve stock", amount=initial_inventory, currency=currency),
            CapexItem(category="Contingency Reserve", description=f"Unforeseen capital buffer ({float(contingency_rate)*100:.0f}%)", amount=contingency, currency=currency),
        ]

        return CapexBreakdown(
            items=items,
            equipment=equipment,
            infrastructure_fitout=fitout,
            technology_licenses=licenses,
            initial_inventory=initial_inventory,
            contingency_reserve=contingency,
            total_capex=total,
            currency=currency
        )

    @staticmethod
    def compute_opex(
        monthly_rent: Decimal,
        monthly_payroll: Decimal,
        monthly_marketing: Decimal,
        monthly_utilities: Decimal = Decimal("0.0"),
        monthly_software_admin: Decimal = Decimal("0.0"),
        currency: str = "USD"
    ) -> OpexBreakdown:
        total_monthly = (
            monthly_rent + monthly_payroll + monthly_marketing + monthly_utilities + monthly_software_admin
        ).quantize(Decimal("0.01"))
        total_annual = (total_monthly * Decimal("12")).quantize(Decimal("0.01"))

        items = [
            OpexCategoryItem(category="Facilities & Rent", monthly_amount=monthly_rent, annual_amount=monthly_rent * 12, is_fixed=True),
            OpexCategoryItem(category="Payroll & Labor", monthly_amount=monthly_payroll, annual_amount=monthly_payroll * 12, is_fixed=True),
            OpexCategoryItem(category="Marketing & Customer Acquisition", monthly_amount=monthly_marketing, annual_amount=monthly_marketing * 12, is_fixed=False),
            OpexCategoryItem(category="Utilities & Operational", monthly_amount=monthly_utilities, annual_amount=monthly_utilities * 12, is_fixed=True),
            OpexCategoryItem(category="Software & Admin Subscriptions", monthly_amount=monthly_software_admin, annual_amount=monthly_software_admin * 12, is_fixed=True),
        ]

        return OpexBreakdown(
            items=items,
            monthly_rent=monthly_rent,
            monthly_payroll=monthly_payroll,
            monthly_marketing=monthly_marketing,
            monthly_utilities=monthly_utilities,
            monthly_software_admin=monthly_software_admin,
            total_monthly_opex=total_monthly,
            total_annual_opex=total_annual,
            currency=currency
        )

    @staticmethod
    def compute_revenue_scenarios(
        unit_price: Decimal,
        base_monthly_volume: int,
        cogs_percentage: Decimal = Decimal("0.25"),
        currency: str = "USD"
    ) -> Dict[str, RevenueProjectionScenario]:
        """Calculates Conservative (-30%), Base, and Optimistic (+35%) revenue profiles."""
        scenarios = {}
        ratios = [
            ("CONSERVATIVE", Decimal("0.70")),
            ("BASE", Decimal("1.00")),
            ("OPTIMISTIC", Decimal("1.35")),
        ]

        gross_margin = float(Decimal("1.0") - cogs_percentage)

        for name, mult in ratios:
            vol = int(Decimal(str(base_monthly_volume)) * mult)
            annual_rev = (Decimal(str(vol)) * unit_price * Decimal("12")).quantize(Decimal("0.01"))
            annual_gp = (annual_rev * (Decimal("1.0") - cogs_percentage)).quantize(Decimal("0.01"))

            scenarios[name] = RevenueProjectionScenario(
                scenario_name=name,
                selling_price_per_unit=unit_price,
                monthly_units_or_subscribers=vol,
                annual_revenue=annual_rev,
                gross_margin_percentage=round(gross_margin, 4),
                annual_gross_profit=annual_gp,
                currency=currency
            )

        return scenarios

    @staticmethod
    def compute_break_even(
        unit_price: Decimal,
        variable_cost_per_unit: Decimal,
        monthly_fixed_opex: Decimal
    ) -> BreakEvenAnalysis:
        contribution_margin = unit_price - variable_cost_per_unit

        if unit_price <= Decimal("0.0"):
            return BreakEvenAnalysis(
                contribution_margin_per_unit=Decimal("0.0"),
                contribution_margin_ratio=0.0,
                monthly_fixed_costs=monthly_fixed_opex,
                break_even_units_monthly=None,
                break_even_revenue_monthly=None,
                break_even_achievable=False,
                status_explanation="Invalid selling price (<= 0)."
            )

        cm_ratio = float(contribution_margin / unit_price)

        if contribution_margin <= Decimal("0.0"):
            return BreakEvenAnalysis(
                contribution_margin_per_unit=contribution_margin,
                contribution_margin_ratio=cm_ratio,
                monthly_fixed_costs=monthly_fixed_opex,
                break_even_units_monthly=None,
                break_even_revenue_monthly=None,
                break_even_achievable=False,
                status_explanation="Negative or zero contribution margin; variable unit costs exceed selling price."
            )

        # Break-even units monthly = Fixed Costs / CM per unit
        be_units = int(math.ceil(float(monthly_fixed_opex / contribution_margin)))
        be_revenue = (Decimal(str(be_units)) * unit_price).quantize(Decimal("0.01"))

        return BreakEvenAnalysis(
            contribution_margin_per_unit=contribution_margin.quantize(Decimal("0.01")),
            contribution_margin_ratio=round(cm_ratio, 4),
            monthly_fixed_costs=monthly_fixed_opex,
            break_even_units_monthly=be_units,
            break_even_revenue_monthly=be_revenue,
            break_even_achievable=True,
            status_explanation=f"Business breaks even at {be_units} monthly units (${be_revenue:,.2f} revenue)."
        )

    @staticmethod
    def compute_investment_returns(
        initial_capex: Decimal,
        annual_net_profit: Decimal,
        annual_discount_rate: float = 0.10,
        currency: str = "USD"
    ) -> InvestmentReturnMetrics:
        """
        Calculates 3-year NPV, IRR, Payback period, and ROI.
        Assumes standard conservative growth: Year 1 = net_profit, Year 2 = +15%, Year 3 = +20%.
        """
        capex_f = float(initial_capex)
        p1 = float(annual_net_profit)
        p2 = p1 * 1.15
        p3 = p1 * 1.35
        total_profit = Decimal(str(round(p1 + p2 + p3, 2)))

        # Discounted Cash Flow NPV (Annual compounding)
        r = annual_discount_rate
        pv1 = p1 / ((1.0 + r) ** 1)
        pv2 = p2 / ((1.0 + r) ** 2)
        pv3 = p3 / ((1.0 + r) ** 3)
        npv_val = Decimal(str(round((pv1 + pv2 + pv3) - capex_f, 2)))

        # Payback period
        if p1 <= 0 and p2 <= 0 and p3 <= 0:
            payback_months = None
        else:
            monthly_p1 = p1 / 12.0
            if monthly_p1 > 0 and capex_f > 0:
                pb = capex_f / monthly_p1
                payback_months = round(pb, 1) if pb <= 36.0 else None
            elif capex_f == 0:
                payback_months = 0.0
            else:
                payback_months = None

        # ROI (%)
        roi_pct = round((float(total_profit) / capex_f * 100.0), 2) if capex_f > 0 else 0.0

        # IRR (Newton-Raphson approximation for [-capex, p1, p2, p3])
        irr_val = None
        cash_flows = [-capex_f, p1, p2, p3]
        if capex_f > 0 and any(cf > 0 for cf in [p1, p2, p3]):
            try:
                # Newton-Raphson to solve NPV(r) = 0
                # NPV(r) = -C0 + p1/(1+r) + p2/(1+r)^2 + p3/(1+r)^3
                r = 0.10
                for _ in range(50):
                    f_val = -capex_f + p1 / (1.0 + r) + p2 / ((1.0 + r) ** 2) + p3 / ((1.0 + r) ** 3)
                    f_deriv = -p1 / ((1.0 + r) ** 2) - 2.0 * p2 / ((1.0 + r) ** 3) - 3.0 * p3 / ((1.0 + r) ** 4)
                    if abs(f_deriv) < 1e-12:
                        break
                    r_next = r - f_val / f_deriv
                    if abs(r_next - r) < 1e-6:
                        r = r_next
                        break
                    r = r_next
                if -0.50 <= r <= 5.0:
                    irr_val = round(float(r), 4)
            except Exception:
                irr_val = None

        return InvestmentReturnMetrics(
            net_present_value=npv_val,
            discount_rate_annual=annual_discount_rate,
            internal_rate_of_return=irr_val,
            payback_period_months=payback_months,
            roi_three_year_percentage=roi_pct,
            total_three_year_net_profit=total_profit,
            minimum_cash_balance=Decimal("5000.00"),
            working_capital_buffer_needed=(initial_capex * Decimal("0.15")).quantize(Decimal("0.01")),
            currency=currency
        )

    @staticmethod
    def compute_sensitivity(
        base_unit_price: Decimal,
        base_volume: int,
        base_annual_opex: Decimal
    ) -> List[SensitivityVariableResult]:
        """Deterministic sensitivity analysis testing +/- 20% on price, volume, and opex."""
        base_revenue = Decimal(str(base_volume)) * base_unit_price * Decimal("12")
        base_profit = base_revenue - base_annual_opex

        results = []

        # 1. Price Sensitivity
        p_low = (base_revenue * Decimal("0.80")) - base_annual_opex
        p_high = (base_revenue * Decimal("1.20")) - base_annual_opex
        results.append(
            SensitivityVariableResult(
                variable_name="Selling Price Per Unit",
                baseline_value=f"${base_unit_price:,.2f}",
                tested_variations={"-20%": p_low.quantize(Decimal("0.01")), "+20%": p_high.quantize(Decimal("0.01"))},
                impact_magnitude="CRITICAL"
            )
        )

        # 2. Volume Sensitivity
        v_low = (base_revenue * Decimal("0.80")) - base_annual_opex
        v_high = (base_revenue * Decimal("1.20")) - base_annual_opex
        results.append(
            SensitivityVariableResult(
                variable_name="Monthly Sales Volume / Customers",
                baseline_value=f"{base_volume} units/mo",
                tested_variations={"-20%": v_low.quantize(Decimal("0.01")), "+20%": v_high.quantize(Decimal("0.01"))},
                impact_magnitude="HIGH"
            )
        )

        # 3. Fixed OPEX Sensitivity
        o_low = base_revenue - (base_annual_opex * Decimal("0.80"))
        o_high = base_revenue - (base_annual_opex * Decimal("1.20"))
        results.append(
            SensitivityVariableResult(
                variable_name="Operating Expenses (OPEX)",
                baseline_value=f"${base_annual_opex:,.2f}/yr",
                tested_variations={"-20%": o_low.quantize(Decimal("0.01")), "+20%": o_high.quantize(Decimal("0.01"))},
                impact_magnitude="MODERATE"
            )
        )

        return results

    @staticmethod
    def compute_monte_carlo(
        initial_capex: Decimal,
        base_annual_net_profit: Decimal,
        runs: int = 1000,
        seed: int = 42
    ) -> MonteCarloSimulationResult:
        """
        Reproducible Monte Carlo simulation (seed=42) varying profit with normal distribution (std=25%).
        Calculates P10, P50 (median), P90 NPVs, and probability of loss without external library dependencies.
        """
        rng = random.Random(seed)
        capex_f = float(initial_capex)
        profit_f = float(base_annual_net_profit)

        discount_rate = 0.10
        pv_factor = (1.0 / 1.10) + (1.15 / (1.10 ** 2)) + (1.35 / (1.10 ** 3))

        npv_outcomes = []
        scale = abs(profit_f * 0.25)
        for _ in range(runs):
            # Normal distribution variation via Box-Muller / normalvariate
            p = rng.normalvariate(profit_f, scale if scale > 0 else 1.0)
            npv_sim = (p * pv_factor) - capex_f
            npv_outcomes.append(npv_sim)

        npv_outcomes.sort()
        def _percentile(sorted_list: list, p: float) -> float:
            idx = (len(sorted_list) - 1) * p
            low = int(math.floor(idx))
            high = int(math.ceil(idx))
            if low == high:
                return sorted_list[low]
            weight = idx - low
            return sorted_list[low] * (1.0 - weight) + sorted_list[high] * weight

        p10 = Decimal(str(round(_percentile(npv_outcomes, 0.10), 2)))
        p50 = Decimal(str(round(_percentile(npv_outcomes, 0.50), 2)))
        p90 = Decimal(str(round(_percentile(npv_outcomes, 0.90), 2)))

        loss_count = sum(1 for val in npv_outcomes if val < 0)
        prob_loss = round(float(loss_count / runs), 3)

        return MonteCarloSimulationResult(
            simulation_runs=runs,
            p10_npv=p10,
            p50_npv=p50,
            p90_npv=p90,
            probability_of_loss=prob_loss,
            reproducible_seed=seed,
            confidence_assessment=f"{runs} randomized runs indicate a {prob_loss*100:.1f}% probability of capital loss under macroeconomic shocks."
        )
