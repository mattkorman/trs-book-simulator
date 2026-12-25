import pandas as pd
import pytest

from trs.book import analyse_book
from trs.lifecycle import run_lifecycle
from trs.pricing import Trade, client_cashflows

LONG = Trade("A", "X", "long", 100_000, 100, spread=0.0045)
SHORT = Trade("B", "X", "short", 100_000, 50, borrow_fee=0.0075)


@pytest.mark.parametrize("final, expected", [(108, 877_958), (92, -722_042)])
def test_long(final, expected):
    assert client_cashflows(LONG, final, 1.5, 0.024, 91)["net"] == pytest.approx(expected, abs=1)


@pytest.mark.parametrize("final, expected", [(45, 440_854), (55, -559_146)])
def test_short(final, expected):
    assert client_cashflows(SHORT, final, 0.8, 0.024, 91)["net"] == pytest.approx(expected, abs=1)


def test_matched_book_earns_both_spreads_and_has_no_net_position():
    market = pd.DataFrame({"price": [100], "bank_funding_spread": [0.002],
                           "lending_fee": [0.001], "market_borrow_fee": [0.004]}, index=["X"])
    short = Trade("B", "X", "short", 100_000, 100, borrow_fee=0.0075)
    row = analyse_book([LONG, short], market, days=360).loc["X"]
    assert row["net_qty"] == 0
    assert row["total_revenue"] == pytest.approx(10_000_000 * (0.0045 + 0.0075))


def test_settlements_add_up_to_total_return():
    """With a flat price, the client only pays funding."""
    life = run_lifecycle(LONG, [100.0] * 91, 0.024)
    assert life["settlement"].sum() == pytest.approx(-10_000_000 * 0.0285 * 90 / 360)
    assert life["collateral"].iloc[-1] == 0


def test_invalid_side():
    with pytest.raises(ValueError):
        Trade("A", "X", "buy", 1, 1)
