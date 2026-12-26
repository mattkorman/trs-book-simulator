# TRS Book Simulator

An educational Python tool showing how an equity Total Return Swap (TRS) book works, from a single trade to the revenue of the whole book.

**All names, prices, rates and fees are fictitious.** No data from any bank or client.

## What is a TRS?
A contract where one side receives the total performance of an asset (price change and dividends) and pays a financing rate. The client gets the economic exposure without owning the shares.

- **Long TRS:** the client receives the performance and pays ESTR + spread.
- **Short TRS:** the client pays the performance and receives ESTR - borrow fee.

## What the simulator does
1. **Prices a trade:** price, dividend and funding flows.
2. **Follows it day by day:** simulated prices, mark-to-market, periodic resets and margin calls.
3. **Nets the book:** longs and shorts on the same stock offset each other (internalisation).
4. **Splits the bank's gross revenue** between unmatched longs, unmatched shorts and internalised positions.
5. **Runs stress scenarios:** rates +50 bps, equities -20%, a stock becoming hard to borrow.

## Formulas (ACT/360)
| Flow (client's view) | Long | Short |
|---|---|---|
| Price | Q x (S1 - S0) | -Q x (S1 - S0) |
| Dividends | +Q x D x pass-through | -Q x D x pass-through |
| Funding | -N x (ESTR + spread) x d/360 | +N x (ESTR - borrow) x d/360 |

Q = quantity, S0/S1 = initial/final price, D = dividend per share, N = notional (Q x S0).

| Bank revenue per year | Rate applied to the notional |
|---|---|
| Unmatched long | client spread - bank funding spread + lending fee |
| Unmatched short | client borrow fee - market borrow fee |
| Matched long and short | client spread + client borrow fee |

## Worked example
Long 100,000 shares at 100 EUR, ESTR 2.4% + 45 bps, 91 days, dividend 1.50 EUR, final price 108 EUR.

| Price | Dividends | Funding | Net to client |
|---|---|---|---|
| +800,000 | +150,000 | -72,042 | **+877,958 EUR** |

## Results on the sample book
![Revenue by source](outputs/revenue.png)

Internalised positions earn both a financing spread and a borrow fee, without any market hedge.

![Price, mark-to-market and collateral](outputs/lifecycle.png)

## Run it
    pip install -r requirements.txt
    python main.py
    python -m pytest

## Structure
| File | Content |
|---|---|
| `trs/pricing.py` | Single trade cash flows |
| `trs/lifecycle.py` | Price simulation, resets, variation margin |
| `trs/book.py` | Internalisation and revenue by source |
| `trs/scenarios.py` | Rates, equity and hard-to-borrow shocks |
| `data/` | Market and trade inputs, editable |
| `tests/` | Unit tests |

## Simplifications
- Simple interest and a flat rate (real swaps compound the daily rate).
- Revenue is gross: no capital, balance sheet or counterparty cost.
- Netting ignores maturity mismatches and recall risk.
- Initial margin is stored on each trade but not simulated.
- The hard-to-borrow scenario assumes client fees can be repriced immediately.
- Scenario client P&L excludes dividends.
