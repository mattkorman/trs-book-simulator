# TRS Book Simulator

A small educational tool showing how an equity Total Return Swap book works:
pricing, daily mark-to-market and margin calls, netting of longs and shorts,
revenue breakdown and stress scenarios.

**All names, prices, rates and fees are fictitious.** No data from any bank or client.

## Run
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

## Simplifications
- ACT/360, simple interest, flat rate (real swaps compound the daily rate).
- Revenue is gross: no capital, balance sheet or counterparty cost.
- Netting uses current quantities and ignores maturity mismatches and recall risk.
- Initial margin is stored on each trade but not simulated.
- The hard-to-borrow scenario assumes client fees can be repriced immediately.
- Scenario client P&L compares each entry price with the shocked price, without dividends.
