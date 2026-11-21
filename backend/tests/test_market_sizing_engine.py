import pytest
from decimal import Decimal
from agents.market_intelligence.market_sizing import MarketSizingEngine


def test_tam_bottom_up():
    tam = MarketSizingEngine.calculate_tam_bottom_up(
        total_potential_customers=20_000,
        annual_revenue_per_customer=Decimal("1500.00")
    )
    assert tam.value == Decimal("30000000.00")
    assert tam.currency == "USD"
    assert "TAM = Total Potential Customers * Annual Revenue Per Customer" in tam.formula


def test_sam_filtration():
    tam_val = Decimal("30000000.00")
    sam = MarketSizingEngine.calculate_sam(
        tam_value=tam_val,
        geographic_serviceable_percentage=Decimal("0.30"),
        channel_reach_percentage=Decimal("0.50")
    )
    # 30,000,000 * 0.30 * 0.50 = 4,500,000.00
    assert sam.value == Decimal("4500000.00")


def test_som_estimation():
    sam_val = Decimal("4500000.00")
    som = MarketSizingEngine.calculate_som(
        sam_value=sam_val,
        realistic_market_share_percentage=Decimal("0.08"),
        timeframe_years=1
    )
    # 4,500,000 * 0.08 = 360,000.00
    assert som.value == Decimal("360000.00")
    assert "Year 1" in som.timeframe


def test_sizing_scenarios():
    scenarios = MarketSizingEngine.generate_scenarios(
        base_tam=Decimal("10000000.00"),
        base_sam=Decimal("2000000.00"),
        base_som=Decimal("200000.00")
    )
    assert scenarios["low"]["tam"] == Decimal("7000000.00")
    assert scenarios["base"]["tam"] == Decimal("10000000.00")
    assert scenarios["high"]["tam"] == Decimal("13000000.00")
