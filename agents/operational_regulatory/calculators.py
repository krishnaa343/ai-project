import math
from decimal import Decimal
from typing import List, Dict, Any, Optional
from shared.schemas import RiskCategory
from agents.operational_regulatory.schemas import (
    StaffingRole,
    WorkforceAssessment,
    OperationalCostItem,
    OperationalCostAssessment,
    OperationalRiskItem,
    LaunchMilestone,
)


class OperationalCalculators:
    """
    Deterministic calculation engine for operational expenditures,
    workforce aggregation, transparent 5x5 risk scoring, and launch scheduling.
    Guarantees exact Decimal arithmetic with zero LLM hallucinations.
    """

    @staticmethod
    def compute_workforce_totals(
        roles: List[StaffingRole]
    ) -> tuple[int, Decimal, Decimal]:
        """Calculates total headcount, monthly payroll, and annual payroll."""
        headcount = 0
        monthly_total = Decimal("0.00")
        for r in roles:
            headcount += r.headcount
            monthly_total += r.total_monthly_cost
        annual_total = (monthly_total * Decimal("12")).quantize(Decimal("0.01"))
        return headcount, monthly_total.quantize(Decimal("0.01")), annual_total

    @staticmethod
    def compute_operational_costs(
        items: List[OperationalCostItem]
    ) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal]:
        """
        Computes one-time setup, monthly fixed, monthly variable,
        total monthly operating costs, and annual operating costs.
        """
        one_time = Decimal("0.00")
        fixed_monthly = Decimal("0.00")
        variable_monthly = Decimal("0.00")

        for item in items:
            one_time += item.one_time_cost
            if item.is_fixed:
                fixed_monthly += item.monthly_cost
            else:
                variable_monthly += item.monthly_cost

        total_monthly = (fixed_monthly + variable_monthly).quantize(Decimal("0.01"))
        total_annual = (total_monthly * Decimal("12")).quantize(Decimal("0.01"))

        return (
            one_time.quantize(Decimal("0.01")),
            fixed_monthly.quantize(Decimal("0.01")),
            variable_monthly.quantize(Decimal("0.01")),
            total_monthly,
            total_annual,
        )

    @staticmethod
    def calculate_risk_score(probability: int, impact: int) -> int:
        """Transparent risk matrix calculation on a 1-5 scale (Score: 1 - 25)."""
        prob = max(1, min(5, probability))
        imp = max(1, min(5, impact))
        return prob * imp

    @staticmethod
    def classify_risk_severity(risk_score: int) -> RiskCategory:
        """Classifies 1-25 risk score into standard RiskCategory."""
        if risk_score >= 16:
            return RiskCategory.CRITICAL
        elif risk_score >= 10:
            return RiskCategory.HIGH
        elif risk_score >= 5:
            return RiskCategory.MEDIUM
        return RiskCategory.LOW

    @staticmethod
    def compute_launch_timeline_totals(
        milestones: List[LaunchMilestone]
    ) -> tuple[int, Decimal]:
        """
        Calculates cumulative launch duration and initial setup capital needed.
        Accounts for stage sequencing.
        """
        total_duration = sum(m.estimated_duration_weeks for m in milestones)
        total_cost = sum(m.estimated_cost for m in milestones).quantize(Decimal("0.01"))
        return total_duration, total_cost
