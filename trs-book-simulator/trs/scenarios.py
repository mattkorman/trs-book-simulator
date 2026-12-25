"""Stress scenarios applied to the whole book."""
from dataclasses import replace

from .book import analyse_book
from .pricing import client_cashflows


def run_scenarios(trades, market, estr, days=90):
    """Bank revenue and client P&L under a few shocks."""
    scenarios = {
        "Base": {},
        "ESTR +50 bps": {"rate": 0.005},
        "Equities -20%": {"price": -0.20},
        "ALPHA turns hard to borrow": {"htb": "ALPHA"},
    }
    results = {}
    for name, shock in scenarios.items():
        shocked_market = market.copy()
        shocked_trades = list(trades)
        shocked_market["price"] *= 1 + shock.get("price", 0.0)
        if ticker := shock.get("htb"):
            shocked_market.loc[ticker, "market_borrow_fee"] += 0.04
            shocked_trades = [
                replace(t, borrow_fee=t.borrow_fee + 0.05)
                if t.ticker == ticker and t.side == "short" else t
                for t in trades]
        revenue = analyse_book(shocked_trades, shocked_market, days)["total_revenue"].sum()
        # Client P&L at the horizon, with the price shock applied to the market price
        pnl = sum(
            client_cashflows(t, shocked_market.loc[t.ticker, "price"], 0.0,
                             estr + shock.get("rate", 0.0), days)["net"]
            for t in shocked_trades)
        results[name] = {"bank_revenue": revenue, "clients_net_pnl": pnl}
    return results
