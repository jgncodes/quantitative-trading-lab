"""Immutable accounting records and value objects"""

from dataclasses import dataclass

from quantlab.backtesting._validation import (
    finite,
    nonnegative,
    normalize_symbol,
    positive,
)


@dataclass(frozen=True, slots=True)
class Fill:
    """One executed trade; positive quantity buys, negative quantity sells."""

    symbol: str
    quantity: float
    price: float
    fee: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "symbol", normalize_symbol(self.symbol))
        object.__setattr__(self, "quantity", finite(self.quantity, "quantity"))
        object.__setattr__(self, "price", positive(self.price, "price"))
        object.__setattr__(self, "fee", nonnegative(self.fee, "fee"))
        if self.quantity == 0:
            raise ValueError("Fill quantity must be nonzero.")
        finite(self.quantity * self.price, "fill notional")


@dataclass(frozen=True, slots=True)
class Position:
    """A nonzero signed holding at its weighted average entry price."""

    symbol: str
    quantity: float
    average_entry_price: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "symbol", normalize_symbol(self.symbol))
        object.__setattr__(self, "quantity", finite(self.quantity, "quantity"))
        object.__setattr__(
            self,
            "average_entry_price",
            positive(self.average_entry_price, "average_entry_price"),
        )
        if self.quantity == 0:
            raise ValueError("Position quantity must be nonzero.")

    def market_value(self, price: float) -> float:
        """Return signed market value at a supplied positive mark"""
        return finite(self.quantity * positive(price, "mark"), "market value")

    def unrealized_pnl(self, price: float) -> float:
        """Return unrealized price P&L, excluding fees."""
        difference = positive(price, "mark") - self.average_entry_price
        return finite(self.quantity * difference, "unrealized P&L")


@dataclass(frozen=True, slots=True)
class Trade:
    """Accepted fill and its immediate ledger effects, in journal order"""

    fill: Fill
    realized_pnl: float
    cash_after: float
    quantity_after: float


@dataclass(frozen=True, slots=True)
class PortfolioSnapshot:
    """Immutable valuation of the ledger at caller-supplied market marks."""

    cash: float
    holdings_value: float
    equity: float
    gross_exposure: float
    net_exposure: float
    short_liability: float
    available_cash: float
    gross_leverage: float | None
    realized_pnl: float
    unrealized_pnl: float
    total_fees: float
    net_pnl: float
