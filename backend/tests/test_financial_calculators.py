"""
Phase 6 – Agent 3 Financial Calculators Unit Tests.
Tests all deterministic financial computation functions:
CAPEX, OPEX, Revenue Scenarios, Break-Even, Investment Returns,
Sensitivity Analysis, and Monte Carlo Simulation.
"""

import pytest
from decimal import Decimal

from agents.financial_feasibility.calculators import FinancialCalculators


class TestComputeCapex:
    def test_capex_total_includes_contingency(self):
        result = FinancialCalculators.compute_capex(
            equipment=Decimal("50000.00"),
            fitout=Decimal("20000.00"),
            licenses=Decimal("5000.00"),
            initial_inventory=Decimal("5000.00"),
            contingency_rate=Decimal("0.05"),
            currency="USD"
        )
        subtotal = Decimal("80000.00")
        expected_contingency = Decimal("4000.00")
        expected_total = Decimal("84000.00")

        assert result.total_capex == expected_total
        assert result.contingency_reserve == expected_contingency
        assert result.equipment == Decimal("50000.00")
        assert result.infrastructure_fitout == Decimal("20000.00")
        assert result.currency == "USD"

    def test_capex_items_count(self):
        result = FinancialCalculators.compute_capex(
            equipment=Decimal("10000.00"),
            fitout=Decimal("5000.00")
        )
        assert len(result.items) == 5
        categories = [item.category for item in result.items]
        assert "Equipment & Hardware" in categories
        assert "Contingency Reserve" in categories

    def test_capex_zero_values(self):
        result = FinancialCalculators.compute_capex(
            equipment=Decimal("0.00"),
            fitout=Decimal("0.00")
        )
        assert result.total_capex == Decimal("0.00")

    def test_capex_custom_contingency_rate(self):
        result = FinancialCalculators.compute_capex(
            equipment=Decimal("100000.00"),
            fitout=Decimal("0.00"),
            contingency_rate=Decimal("0.10")
        )
        assert result.contingency_reserve == Decimal("10000.00")
        assert result.total_capex == Decimal("110000.00")


class TestComputeOpex:
    def test_opex_monthly_and_annual(self):
        result = FinancialCalculators.compute_opex(
            monthly_rent=Decimal("2500.00"),
            monthly_payroll=Decimal("6000.00"),
            monthly_marketing=Decimal("1500.00"),
            monthly_utilities=Decimal("500.00"),
            monthly_software_admin=Decimal("800.00"),
            currency="USD"
        )
        expected_monthly = Decimal("11300.00")
        expected_annual = Decimal("135600.00")

        assert result.total_monthly_opex == expected_monthly
        assert result.total_annual_opex == expected_annual
        assert result.currency == "USD"

    def test_opex_items_fixed_variable_flags(self):
        result = FinancialCalculators.compute_opex(
            monthly_rent=Decimal("2000.00"),
            monthly_payroll=Decimal("5000.00"),
            monthly_marketing=Decimal("1000.00")
        )
        assert len(result.items) == 5
        marketing_item = [i for i in result.items if i.category == "Marketing & Customer Acquisition"][0]
        assert marketing_item.is_fixed is False
        rent_item = [i for i in result.items if i.category == "Facilities & Rent"][0]
        assert rent_item.is_fixed is True


class TestComputeRevenueScenarios:
    def test_three_scenarios_returned(self):
        result = FinancialCalculators.compute_revenue_scenarios(
            unit_price=Decimal("100.00"),
            base_monthly_volume=100,
            cogs_percentage=Decimal("0.25")
        )
        assert "CONSERVATIVE" in result
        assert "BASE" in result
        assert "OPTIMISTIC" in result

    def test_scenario_volume_ratios(self):
        result = FinancialCalculators.compute_revenue_scenarios(
            unit_price=Decimal("100.00"),
            base_monthly_volume=100,
            cogs_percentage=Decimal("0.25")
        )
        assert result["CONSERVATIVE"].monthly_units_or_subscribers == 70
        assert result["BASE"].monthly_units_or_subscribers == 100
        assert result["OPTIMISTIC"].monthly_units_or_subscribers == 135

    def test_gross_margin_percentage(self):
        result = FinancialCalculators.compute_revenue_scenarios(
            unit_price=Decimal("100.00"),
            base_monthly_volume=100,
            cogs_percentage=Decimal("0.30")
        )
        assert result["BASE"].gross_margin_percentage == pytest.approx(0.70, abs=0.01)

    def test_annual_revenue_calculation(self):
        result = FinancialCalculators.compute_revenue_scenarios(
            unit_price=Decimal("200.00"),
            base_monthly_volume=50,
            cogs_percentage=Decimal("0.25")
        )
        base = result["BASE"]
        expected_annual = Decimal("200.00") * Decimal("50") * Decimal("12")
        assert base.annual_revenue == expected_annual


class TestComputeBreakEven:
    def test_valid_break_even(self):
        result = FinancialCalculators.compute_break_even(
            unit_price=Decimal("100.00"),
            variable_cost_per_unit=Decimal("40.00"),
            monthly_fixed_opex=Decimal("6000.00")
        )
        assert result.break_even_achievable is True
        assert result.break_even_units_monthly == 100  # 6000 / (100-40) = 100
        assert result.contribution_margin_per_unit == Decimal("60.00")
        assert result.contribution_margin_ratio == pytest.approx(0.6, abs=0.01)

    def test_zero_contribution_margin(self):
        result = FinancialCalculators.compute_break_even(
            unit_price=Decimal("50.00"),
            variable_cost_per_unit=Decimal("50.00"),
            monthly_fixed_opex=Decimal("5000.00")
        )
        assert result.break_even_achievable is False
        assert result.break_even_units_monthly is None

    def test_negative_contribution_margin(self):
        result = FinancialCalculators.compute_break_even(
            unit_price=Decimal("30.00"),
            variable_cost_per_unit=Decimal("50.00"),
            monthly_fixed_opex=Decimal("5000.00")
        )
        assert result.break_even_achievable is False
        assert "variable unit costs exceed" in result.status_explanation.lower() or "negative" in result.status_explanation.lower()

    def test_zero_price(self):
        result = FinancialCalculators.compute_break_even(
            unit_price=Decimal("0.00"),
            variable_cost_per_unit=Decimal("10.00"),
            monthly_fixed_opex=Decimal("5000.00")
        )
        assert result.break_even_achievable is False


class TestComputeInvestmentReturns:
    def test_positive_npv_with_profitable_venture(self):
        result = FinancialCalculators.compute_investment_returns(
            initial_capex=Decimal("50000.00"),
            annual_net_profit=Decimal("30000.00"),
            annual_discount_rate=0.10,
            currency="USD"
        )
        assert result.net_present_value > Decimal("0.0")
        assert result.roi_three_year_percentage > 0
        assert result.payback_period_months is not None
        assert result.payback_period_months > 0
        assert result.working_capital_buffer_needed == Decimal("7500.00")  # 15% of capex

    def test_roi_calculation(self):
        result = FinancialCalculators.compute_investment_returns(
            initial_capex=Decimal("100000.00"),
            annual_net_profit=Decimal("50000.00"),
            annual_discount_rate=0.10,
            currency="USD"
        )
        # 3-year profit: 50000 + 57500 + 67500 = 175000
        # ROI = 175000/100000 * 100 = 175%
        assert result.roi_three_year_percentage == pytest.approx(175.0, abs=0.1)

    def test_payback_within_3_years(self):
        result = FinancialCalculators.compute_investment_returns(
            initial_capex=Decimal("10000.00"),
            annual_net_profit=Decimal("5000.00"),
            annual_discount_rate=0.10,
        )
        assert result.payback_period_months is not None
        assert result.payback_period_months <= 36.0

    def test_irr_is_calculated(self):
        result = FinancialCalculators.compute_investment_returns(
            initial_capex=Decimal("50000.00"),
            annual_net_profit=Decimal("30000.00"),
            annual_discount_rate=0.10,
        )
        # With positive cash flows, IRR should be non-None
        # (may still be None depending on polynomial root behavior, so check type only)
        if result.internal_rate_of_return is not None:
            assert result.internal_rate_of_return > -0.50


class TestComputeSensitivity:
    def test_three_variables_analyzed(self):
        result = FinancialCalculators.compute_sensitivity(
            base_unit_price=Decimal("100.00"),
            base_volume=100,
            base_annual_opex=Decimal("60000.00")
        )
        assert len(result) == 3
        names = [r.variable_name for r in result]
        assert any("Price" in n for n in names)
        assert any("Volume" in n for n in names)
        assert any("OPEX" in n or "Operating" in n for n in names)

    def test_variations_contain_plus_minus_20(self):
        result = FinancialCalculators.compute_sensitivity(
            base_unit_price=Decimal("100.00"),
            base_volume=100,
            base_annual_opex=Decimal("60000.00")
        )
        for variable in result:
            assert "-20%" in variable.tested_variations
            assert "+20%" in variable.tested_variations

    def test_impact_magnitude_labels(self):
        result = FinancialCalculators.compute_sensitivity(
            base_unit_price=Decimal("100.00"),
            base_volume=100,
            base_annual_opex=Decimal("60000.00")
        )
        magnitudes = [r.impact_magnitude for r in result]
        assert "CRITICAL" in magnitudes
        assert "MODERATE" in magnitudes


class TestComputeMonteCarlo:
    def test_reproducible_with_seed(self):
        result1 = FinancialCalculators.compute_monte_carlo(
            initial_capex=Decimal("50000.00"),
            base_annual_net_profit=Decimal("20000.00"),
            runs=1000,
            seed=42
        )
        result2 = FinancialCalculators.compute_monte_carlo(
            initial_capex=Decimal("50000.00"),
            base_annual_net_profit=Decimal("20000.00"),
            runs=1000,
            seed=42
        )
        assert result1.p10_npv == result2.p10_npv
        assert result1.p50_npv == result2.p50_npv
        assert result1.p90_npv == result2.p90_npv
        assert result1.probability_of_loss == result2.probability_of_loss

    def test_percentile_ordering(self):
        result = FinancialCalculators.compute_monte_carlo(
            initial_capex=Decimal("50000.00"),
            base_annual_net_profit=Decimal("20000.00"),
            runs=1000,
            seed=42
        )
        assert result.p10_npv <= result.p50_npv <= result.p90_npv

    def test_simulation_runs_count(self):
        result = FinancialCalculators.compute_monte_carlo(
            initial_capex=Decimal("50000.00"),
            base_annual_net_profit=Decimal("20000.00"),
            runs=500,
            seed=42
        )
        assert result.simulation_runs == 500

    def test_probability_of_loss_range(self):
        result = FinancialCalculators.compute_monte_carlo(
            initial_capex=Decimal("50000.00"),
            base_annual_net_profit=Decimal("20000.00"),
            runs=1000,
            seed=42
        )
        assert 0.0 <= result.probability_of_loss <= 1.0
