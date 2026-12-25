"""Pricing of a single equity Total Return Swap (ACT/360, simple interest)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Trade:
    client: str
    ticker: str
    side: str                  # "long" or "short" (client's view)
    quantity: int
    initial_price: float
    spread: float = 0.0        # long only: client pays ESTR + spread
    borrow_fee: float = 0.0    # short only: client receives ESTR - borrow_fee
    dividend_pct: float = 1.0  # share of the dividend passed through
    im_rate: float = 0.15      # initial margin, as a share of notional

    def __post_init__(self):
        if self.side not in ("long", "short"):
            raise ValueError(f"side must be 'long' or 'short', got {self.side!r}")
        if self.quantity <= 0 or self.initial_price <= 0:
            raise ValueError("quantity and initial_price must be positive")

    @property
    def sign(self) -> int:
        return 1 if self.side == "long" else -1

    @property
    def notional(self) -> float:
        return self.quantity * self.initial_price


def funding_leg(trade, notional, estr, days):
    """Funding cash flow seen by the client (negative = client pays)."""
    year_fraction = days / 360
    if trade.side == "long":
        return -notional * (estr + trade.spread) * year_fraction
    return notional * (estr - trade.borrow_fee) * year_fraction


def client_cashflows(trade, final_price, dividend_per_share, estr, days):
    """Price, dividend and funding flows seen by the client."""
    price = trade.sign * trade.quantity * (final_price - trade.initial_price)
    dividend = trade.sign * trade.quantity * dividend_per_share * trade.dividend_pct
    funding = funding_leg(trade, trade.notional, estr, days)
    return {"price": price, "dividend": dividend, "funding": funding,
            "net": price + dividend + funding}
