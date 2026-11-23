"""
Phase 7 – Agent 4 Operational Calculators Unit Tests.
Tests deterministic workforce aggregation, operational cost arithmetic,
transparent 5x5 risk scoring, and launch timeline accumulation.
"""

import pytest
from decimal import Decimal
from shared.schemas import RiskCategory
from agents.operational_regulatory.schemas import (
    StaffingRole,
    OperationalCostItem,
    LaunchMilestone,
)
from agents.operational_regulatory.calculators import OperationalCalculators


class TestOperationalCalculators:
    def test_compute_workforce_totals(self):
        roles = [
            StaffingRole(
                role_title="General Manager",
                headcount=1,
                monthly_salary_per_person=Decimal("5000.00"),
                total_monthly_cost=Decimal("5000.00"),
                total_annual_cost=Decimal("60000.00")
            ),
            StaffingRole(
                role_title="Technician",
                headcount=2,
                monthly_salary_per_person=Decimal("3000.00"),
                total_monthly_cost=Decimal("6000.00"),
                total_annual_cost=Decimal("72000.00")
            )
        ]
        headcount, monthly, annual = OperationalCalculators.compute_workforce_totals(roles)
        assert headcount == 3
        assert monthly == Decimal("11000.00")
        assert annual == Decimal("132000.00")

    def test_compute_operational_costs(self):
        items = [
            OperationalCostItem(
                category="Rent",
                description="Commercial lease",
                one_time_cost=Decimal("0.00"),
                monthly_cost=Decimal("3000.00"),
                annual_cost=Decimal("36000.00"),
                is_fixed=True
            ),
            OperationalCostItem(
                category="Permits",
                description="Initial business license",
                one_time_cost=Decimal("1500.00"),
                monthly_cost=Decimal("100.00"),
                annual_cost=Decimal("1200.00"),
                is_fixed=True
            ),
            OperationalCostItem(
                category="Shipping",
                description="Variable courier and packaging",
                one_time_cost=Decimal("0.00"),
                monthly_cost=Decimal("800.00"),
                annual_cost=Decimal("9600.00"),
                is_fixed=False
            )
        ]
        one_time, fixed_m, var_m, tot_m, tot_a = OperationalCalculators.compute_operational_costs(items)
        assert one_time == Decimal("1500.00")
        assert fixed_m == Decimal("3100.00")
        assert var_m == Decimal("800.00")
        assert tot_m == Decimal("3900.00")
        assert tot_a == Decimal("46800.00")

    def test_calculate_risk_score(self):
        assert OperationalCalculators.calculate_risk_score(1, 1) == 1
        assert OperationalCalculators.calculate_risk_score(3, 4) == 12
        assert OperationalCalculators.calculate_risk_score(5, 5) == 25
        # Test boundary clamping
        assert OperationalCalculators.calculate_risk_score(0, 10) == 5  # 1 * 5 = 5

    def test_classify_risk_severity(self):
        assert OperationalCalculators.classify_risk_severity(25) == RiskCategory.CRITICAL
        assert OperationalCalculators.classify_risk_severity(16) == RiskCategory.CRITICAL
        assert OperationalCalculators.classify_risk_severity(12) == RiskCategory.HIGH
        assert OperationalCalculators.classify_risk_severity(8) == RiskCategory.MEDIUM
        assert OperationalCalculators.calculate_risk_score(1, 2) == 2
        assert OperationalCalculators.classify_risk_severity(2) == RiskCategory.LOW

    def test_compute_launch_timeline_totals(self):
        milestones = [
            LaunchMilestone(
                milestone_id="M-01",
                phase_number=1,
                name="Formation",
                description="Legal entity",
                dependencies=[],
                responsible_role="Founder",
                estimated_duration_weeks=2,
                required_approvals=[],
                estimated_cost=Decimal("500.00"),
                completion_criteria="Done"
            ),
            LaunchMilestone(
                milestone_id="M-02",
                phase_number=2,
                name="Lease",
                description="Site lease",
                dependencies=["M-01"],
                responsible_role="Manager",
                estimated_duration_weeks=3,
                required_approvals=[],
                estimated_cost=Decimal("5000.00"),
                completion_criteria="Done"
            )
        ]
        duration, cost = OperationalCalculators.compute_launch_timeline_totals(milestones)
        assert duration == 5
        assert cost == Decimal("5500.00")
