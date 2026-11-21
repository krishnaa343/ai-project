import math
from typing import List
from agents.competitor_intelligence.schemas import PriceDistribution


class PriceDistributionEngine:
    """
    Deterministic statistical calculation engine for competitor price distributions.
    Computes min, P10, median (P50), P90, max, mean, and standard deviation.
    """

    @staticmethod
    def calculate_distribution(prices: List[float], currency: str = "USD") -> PriceDistribution:
        if not prices:
            return PriceDistribution(
                min=0.0, p10=0.0, p50=0.0, p90=0.0, max=0.0,
                mean=0.0, std=0.0, currency=currency, sample_count=0, confidence=0.0
            )

        sorted_prices = sorted(prices)
        n = len(sorted_prices)

        def percentile(p: float) -> float:
            if n == 1:
                return sorted_prices[0]
            k = (n - 1) * p
            f = math.floor(k)
            c = math.ceil(k)
            if f == c:
                return sorted_prices[int(k)]
            d0 = sorted_prices[int(f)] * (c - k)
            d1 = sorted_prices[int(c)] * (k - f)
            return round(d0 + d1, 2)

        mean_val = round(sum(sorted_prices) / n, 2)
        variance = sum((x - mean_val) ** 2 for x in sorted_prices) / n
        std_val = round(math.sqrt(variance), 2)

        return PriceDistribution(
            min=round(sorted_prices[0], 2),
            p10=percentile(0.10),
            p50=percentile(0.50),
            p90=percentile(0.90),
            max=round(sorted_prices[-1], 2),
            mean=mean_val,
            std=std_val,
            currency=currency,
            sample_count=n,
            confidence=0.90 if n >= 3 else 0.70
        )
