"""Run the demo: python main.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from trs.book import analyse_book
from trs.lifecycle import run_lifecycle, simulate_prices
from trs.pricing import Trade, client_cashflows
from trs.scenarios import run_scenarios

ROOT = Path(__file__).parent
ESTR = 0.024   # assumption, not a live market rate
DAYS = 90


def main():
    market = pd.read_csv(ROOT / "data/market.csv", index_col="ticker")
    trades = [Trade(**row) for row in
              pd.read_csv(ROOT / "data/trades.csv").to_dict("records")]
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)

    print("\n1. One trade: client flows if the stock ends at 108")
    for key, value in client_cashflows(trades[0], 108, 1.5, ESTR, 91).items():
        print(f"   {key:<9}{value:>14,.0f} EUR")

    print(f"\n2. Book revenue over {DAYS} days")
    book = analyse_book(trades, market, DAYS)
    print(book.round(0).to_string())

    print("\n3. Scenarios")
    for name, r in run_scenarios(trades, market, ESTR, DAYS).items():
        print(f"   {name:<28} bank {r['bank_revenue']:>10,.0f}"
              f"   clients {r['clients_net_pnl']:>12,.0f}")

    trade = trades[0]
    prices = simulate_prices(trade.initial_price,
                             market.loc[trade.ticker, "volatility"], DAYS)
    life = run_lifecycle(trade, prices, ESTR, dividends={45: 1.5})
    life.to_csv(out / "lifecycle.csv", index=False)
    book.to_csv(out / "book.csv")

    columns = ["long_revenue", "short_revenue", "internalised_revenue"]
    ax = book[columns].plot(kind="bar", stacked=True, figsize=(8, 4.5), rot=0)
    ax.set_title(f"Bank revenue by source ({DAYS} days, fictitious data)")
    ax.set_ylabel("EUR")
    ax.figure.tight_layout()
    ax.figure.savefig(out / "revenue.png", dpi=150)

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    top.plot(life["day"], life["price"])
    top.set_title(f"{trade.ticker} simulated price")
    bottom.plot(life["day"], life["mtm"], label="MtM (client)")
    bottom.step(life["day"], life["collateral"], where="post",
                label="Collateral posted by client")
    bottom.axhline(0, color="grey", linewidth=0.8)
    bottom.set_xlabel("day")
    bottom.legend()
    fig.tight_layout()
    fig.savefig(out / "lifecycle.png", dpi=150)
    print(f"\nCharts and CSV files written to {out.name}/")


if __name__ == "__main__":
    main()
