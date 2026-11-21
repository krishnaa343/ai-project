import pytest
from agents.competitor_intelligence.positioning import PriceDistributionEngine


def test_price_distribution_statistical_calculations():
    prices = [100.0, 150.0, 200.0, 300.0, 500.0]
    dist = PriceDistributionEngine.calculate_distribution(prices, currency="USD")

    assert dist.min == 100.0
    assert dist.max == 500.0
    assert dist.p50 == 200.0  # Median
    assert dist.mean == 250.0
    assert dist.sample_count == 5
    assert dist.currency == "USD"
    assert dist.confidence == 0.90


def test_empty_prices_handling():
    dist = PriceDistributionEngine.calculate_distribution([], currency="USD")
    assert dist.sample_count == 0
    assert dist.min == 0.0
    assert dist.mean == 0.0
    assert dist.confidence == 0.0
