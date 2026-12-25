"""Daily life of a TRS: mark-to-market, periodic resets and margin calls."""
import numpy as np
import pandas as pd


def simulate_prices(initial_price, volatility, days, seed=42):
    """Geometric Brownian motion without drift, one point per calendar day."""
    rng = np.random.default_rng(seed)
    dt = 1 / 365
    shocks = rng.standard_normal(days)
    log_returns = -0.5 * volatility**2 * dt + volatility * np.sqrt(dt) * shocks
    return initial_price * np.exp(np.concatenate([[0.0], log_returns.cumsum()]))


def run_lifecycle(trade, prices, estr, dividends=None, reset_every=30,
                  threshold=0.0, min_transfer=50_000):
    """Return one row per day.

    MtM is seen by the client since the last reset. `collateral` is the variation
    margin posted by the client (negative = posted by the bank). At each reset the
    MtM is paid in cash and the reference price moves to the current price.
    Dividends are a {day: amount per share} mapping.
    """
    dividends = dividends or {}
    reference, accrued_div, accrued_funding, collateral = prices[0], 0.0, 0.0, 0.0
    rows = []
    for day in range(1, len(prices)):
        price = prices[day]
        notional = trade.quantity * reference
        rate = (-(estr + trade.spread) if trade.side == "long"
                else estr - trade.borrow_fee)
        accrued_funding += notional * rate / 360
        accrued_div += (trade.sign * trade.quantity * dividends.get(day, 0.0)
                        * trade.dividend_pct)
        mtm = (trade.sign * trade.quantity * (price - reference)
               + accrued_div + accrued_funding)

        settlement = 0.0
        if day % reset_every == 0 or day == len(prices) - 1:
            settlement, mtm = mtm, 0.0
            reference, accrued_div, accrued_funding = price, 0.0, 0.0

        # CSA: collateral covers the exposure above the threshold
        exposure = -np.sign(mtm) * max(abs(mtm) - threshold, 0.0)
        call = exposure - collateral
        if abs(call) < min_transfer and settlement == 0.0:
            call = 0.0
        collateral += call
        rows.append({"day": day, "price": price, "mtm": mtm,
                     "margin_call": call, "collateral": collateral,
                     "settlement": settlement})
    return pd.DataFrame(rows)
