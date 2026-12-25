"""Netting of a TRS book and breakdown of the bank's revenue.

For each ticker, long and short client positions offset each other
(internalisation). Only the residual is hedged in the market.

Revenue per year, on the relevant notional:
  unmatched long : client spread - bank funding spread + stock lending fee
  unmatched short: client borrow fee - market borrow fee
  matched        : client spread (long) + client borrow fee (short)
"""
import pandas as pd


def _average(trades, attribute):
    quantity = sum(t.quantity for t in trades)
    if quantity == 0:
        return 0.0
    return sum(getattr(t, attribute) * t.quantity for t in trades) / quantity


def analyse_book(trades, market, days=90):
    """`market` is a DataFrame indexed by ticker with the columns
    price, bank_funding_spread, lending_fee and market_borrow_fee."""
    rows = []
    year_fraction = days / 360
    for ticker in sorted({t.ticker for t in trades}):
        m = market.loc[ticker]
        longs = [t for t in trades if t.ticker == ticker and t.side == "long"]
        shorts = [t for t in trades if t.ticker == ticker and t.side == "short"]
        long_qty = sum(t.quantity for t in longs)
        short_qty = sum(t.quantity for t in shorts)
        matched = min(long_qty, short_qty)
        net_long, net_short = long_qty - matched, short_qty - matched
        spread = _average(longs, "spread")
        borrow = _average(shorts, "borrow_fee")

        value = m["price"] * year_fraction
        rows.append({
            "ticker": ticker,
            "long_qty": long_qty,
            "short_qty": short_qty,
            "matched_qty": matched,
            "net_qty": net_long - net_short,
            "long_revenue": net_long * value
            * (spread - m["bank_funding_spread"] + m["lending_fee"]),
            "short_revenue": net_short * value * (borrow - m["market_borrow_fee"]),
            "internalised_revenue": matched * value * (spread + borrow),
        })
    result = pd.DataFrame(rows).set_index("ticker")
    result["total_revenue"] = result[
        ["long_revenue", "short_revenue", "internalised_revenue"]].sum(axis=1)
    return result
