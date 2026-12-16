"""Chronological close-signal / next-open execution simulation."""

from collections.abc import Mapping
from math import fsum

import pandas as pd

from quantlab.backtesting._validation import positive
from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.execution import (
    generate_orders,
    simulate_fill,
    validate_targets,
)
from quantlab.backtesting.market import MarketBars
from quantlab.backtesting.portfolio import Portfolio, PortfolioConstraintError
from quantlab.backtesting.results import (
    BacktestResult,
    EquityRecord,
    OrderBatch,
)
from quantlab.strategies.base import Strategy, StrategyContext


def _marks(frame: pd.DataFrame, row: int) -> dict[str, float]:
    return {str(symbol): float(price) for symbol, price in frame.iloc[row].items()}


class BacktestEngine:
    """each run starts with a fresh portfolio"""

    def __init__(
        self,
        initial_cash: float = 10_000.0,
        *,
        max_gross_leverage: float = 1.0,
        costs: TradingCosts | None = None,
    ) -> None:
        self.initial_cash = positive(initial_cash, "initial_cash")
        self.max_gross_leverage = positive(max_gross_leverage, "max_gross_leverage")
        self.costs = costs if costs is not None else TradingCosts()

    def _execute(
        self,
        portfolio: Portfolio,
        targets: Mapping[str, float],
        signal_at: pd.Timestamp,
        execution_at: pd.Timestamp,
        marks: Mapping[str, float],
    ) -> OrderBatch:

        orders = generate_orders(targets, portfolio.positions)
        target_items = tuple(sorted(targets.items()))

        if not orders:
            return OrderBatch(signal_at, execution_at, target_items, (), (), "noop")

        fills = tuple(
            simulate_fill(order, marks[order.symbol], self.costs) for order in orders
        )

        try:
            trades = portfolio.execute_batch(fills, marks)
        except PortfolioConstraintError as exc:
            return OrderBatch(
                signal_at, execution_at, target_items, orders, (), "rejected", str(exc)
            )

        return OrderBatch(
            signal_at, execution_at, target_items, orders, trades, "filled"
        )

    def run(self, bars: MarketBars, strategy: Strategy) -> BacktestResult:
        """Run strictly in supplied session order; never fill at the signal close.

        Strategy objects are caller-owned; use a fresh instance for each run
        if they retain internal state. Missing bars fail before simulation.
        """
        bars = MarketBars(bars.opens, bars.closes)
        portfolio = Portfolio(
            self.initial_cash, max_gross_leverage=self.max_gross_leverage
        )
        history: list[EquityRecord] = []
        batches: list[OrderBatch] = []
        pending: tuple[pd.Timestamp, dict[str, float]] | None = None
        symbols = {str(symbol) for symbol in bars.closes.columns}

        for i, label in enumerate(bars.closes.index):
            timestamp = pd.Timestamp(label)
            open_marks = _marks(bars.opens, i)
            opening_equity = portfolio.snapshot(open_marks).equity
            notional = commissions = slippage = 0.0

            if pending is not None:
                signal_at, targets = pending
                batch = self._execute(
                    portfolio, targets, signal_at, timestamp, open_marks
                )
                batches.append(batch)
                notional = fsum(
                    abs(t.fill.quantity * t.fill.price) for t in batch.trades
                )
                commissions = fsum(t.fill.fee for t in batch.trades)
                slippage = fsum(
                    abs(t.fill.quantity) * abs(t.fill.price - open_marks[t.fill.symbol])
                    for t in batch.trades
                )
                pending = None

            snapshot = portfolio.snapshot(_marks(bars.closes, i))
            turnover = notional / opening_equity if opening_equity > 0 else None
            history.append(
                EquityRecord(
                    timestamp, snapshot, notional, turnover, commissions, slippage
                )
            )

            context = StrategyContext(
                timestamp,
                bars.closes.iloc[: i + 1].copy(deep=True),
                portfolio.positions,
                snapshot,
            )

            decision = strategy.on_close(context)

            if decision is not None:
                targets = validate_targets(decision, symbols)
                pending = (timestamp, targets)

        if pending is not None:
            signal_at, targets = pending
            batches.append(
                OrderBatch(
                    signal_at,
                    None,
                    tuple(sorted(targets.items())),
                    (),
                    (),
                    "expired",
                    "No following session.",
                )
            )

        return BacktestResult(self.initial_cash, tuple(history), tuple(batches))
