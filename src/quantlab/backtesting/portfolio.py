"""Single currency, average cost portfolio ledger for simulated fills"""

from math import fsum
from collections.abc import Mapping, Sequence
from quantlab.backtesting.positions import apply_fill
from quantlab.backtesting._validation import finite, positive
from quantlab.backtesting.models import Fill, PortfolioSnapshot, Position, Trade

# Absolute tolerance for floating-point currency comparisons only.
_CASH_TOLERANCE = 1e-9

class PortfolioConstraintError(ValueError):
    """A proposed fill batch violates the educational capital policy."""


def _mark(prices: Mapping[str, float], symbol: str) -> float:
    if symbol not in prices:
        raise ValueError(f"Missing market price for {symbol}.")
    return positive(prices[symbol], f"market price for {symbol}")


def _snapshot(*, cash: float, positions: Mapping[str, Position], 
              prices: Mapping[str, float], realized: float, fees: float, 
) -> PortfolioSnapshot:
    values: list[float] = []
    unrealized_values: list[float] = []
    for symbol, position in positions.items():
        price = _mark(prices, symbol)
        values.append(position.market_value(price))
        unrealized_values.append(position.unrealized_pnl(price))
    net = fsum(values)
    gross = fsum(abs(value) for value in values)
    short = fsum(-value for value in values if value < 0)
    equity = fsum((cash, net))
    unrealized = fsum(unrealized_values)
    available = fsum((cash, -short))
    net_pnl = fsum((realized, unrealized, -fees))
    leverage = finite(gross / equity, "gross leverage") if equity > 0 else None
    return PortfolioSnapshot(
        cash=cash,
        holdings_value=net,
        equity=equity,
        gross_exposure=gross,
        net_exposure=net,
        short_liability=short,
        available_cash=available,
        gross_leverage=leverage,
        realized_pnl=realized,
        unrealized_pnl=unrealized,
        total_fees=fees,
        net_pnl=net_pnl,
    )


class Portfolio:
    """Ledger accepting atomic fill batches; no brokerage or time scheduling.

    All marks and fills are in one common currency. Short proceeds are reserved
    at current liability value; no cash borrowing for risk-increasing fills
    """

    def __init__(
        self, initial_cash: float, *, max_gross_leverage: float = 1.0
    ) -> None:
        self._initial_cash = positive(initial_cash, "initial_cash")
        self._max_gross_leverage = positive(max_gross_leverage, "max_gross_leverage")
        self._cash = self._initial_cash
        self._positions: dict[str, Position] = {}
        self._trades: list[Trade] = []
        self._realized = 0.0
        self._fees = 0.0

    @property
    def initial_cash(self) -> float:
        """Original capital; deposits and withdrawals are not supported."""
        return self._initial_cash

    @property
    def max_gross_leverage(self) -> float:
        """Configured gross exposure divided by positive equity limit."""
        return self._max_gross_leverage

    @property
    def cash(self) -> float:
        """Cash ledger balance, including short proceeds."""
        return self._cash

    @property
    def positions(self) -> dict[str, Position]:
        """Return a defensive copy of current nonzero positions."""
        return self._positions.copy()

    @property
    def trades(self) -> tuple[Trade, ...]:
        """Return immutable accepted journal records in execution order."""
        return tuple(self._trades)

    def snapshot(self, prices: Mapping[str, float]) -> PortfolioSnapshot:
        """Value all open positions; never invent or reuse a missing mark."""
        return _snapshot(
            cash=self._cash,
            positions=self._positions,
            prices=prices,
            realized=self._realized,
            fees=self._fees,
        )

    def execute(self, fill: Fill, prices: Mapping[str, float]) -> Trade:
        """Record one executed fill, using explicit marks for risk checks."""
        return self.execute_batch((fill,), prices)[0]

    def execute_batch(
        self, fills: Sequence[Fill], prices: Mapping[str, float]
    ) -> tuple[Trade, ...]:
        """Apply fills in order, committing all or none after final risk checks.

        Require a mark for each previously held or traded symbol. A batch of
        purely reducing fills may execute during a capital or leverage breach.
        """
        if not fills:
            raise ValueError("At least one fill is required.")
        for symbol in self._positions:
            _mark(prices, symbol)
        for fill in fills:
            _mark(prices, fill.symbol)

        positions = self._positions.copy()
        cash, realized, fees = self._cash, self._realized, self._fees
        trades: list[Trade] = []
        reducing_only = True

        for fill in fills:
            old = positions.get(fill.symbol)
            if (
                old is None
                or (old.quantity > 0) == (fill.quantity > 0)
                or abs(fill.quantity) > abs(old.quantity)
            ):
                reducing_only = False
            updated, trade_pnl = apply_fill(old, fill)
            cash = fsum((cash, -fill.quantity * fill.price, -fill.fee))
            realized = fsum((realized, trade_pnl))
            fees = fsum((fees, fill.fee))
            if updated is None:
                positions.pop(fill.symbol, None)
            else:
                positions[fill.symbol] = updated
            trades.append(
                Trade(fill, trade_pnl, cash, updated.quantity if updated else 0.0)
            )

        state = _snapshot(
            cash=cash, positions=positions, prices=prices, realized=realized, fees=fees
        )
        if not reducing_only:
            if state.equity <= 0:
                raise PortfolioConstraintError("Positive equity is required.")
            if state.available_cash < -_CASH_TOLERANCE:
                raise PortfolioConstraintError("Insufficient unencumbered cash.")
            # Compare dollar exposure, avoiding division at the threshold.
            limit = self._max_gross_leverage * state.equity
            if state.gross_exposure - limit > _CASH_TOLERANCE:
                raise PortfolioConstraintError("Gross leverage limit exceeded.")

        self._positions = positions
        self._cash, self._realized, self._fees = cash, realized, fees
        self._trades.extend(trades)
        return tuple(trades)