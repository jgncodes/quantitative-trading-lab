"""Offline hand-checkable simulations; optional historical buy-and-hold"""

import argparse
from collections.abc import Mapping

import pandas as pd

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.backtesting.results import BacktestResult
from quantlab.strategies.base import StrategyContext


class BuyAndHold:
    """Buy a fixed quantity after the first observed close, then hold"""

    def __init__(self, symbol: str, quantity: float) -> None:
        self.symbol = symbol
        self.quantity = quantity

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:

        if len(context.closes) == 1:
            return {self.symbol: self.quantity}

        return None


class ScheduledPair:
    """A scheduled accounting example, NOT a statistical trading strategy"""

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:

        if len(context.closes) == 1:
            return {"A": 25, "B": -25}

        if len(context.closes) == 2:
            return {}

        return None


def show(name: str, result: BacktestResult) -> None:
    print(f"\n{name}")
    print(
        result.equity_frame()[
            ["cash", "equity", "gross_exposure", "commissions", "slippage"]
        ].to_string()
    )

    for batch in result.batches:
        print(batch.signal_at.date(), "->", batch.execution_at, batch.status)
        for trade in batch.trades:
            print(" ", trade.fill, "realized P&L:", trade.realized_pnl)

    print(f"Final equity: {result.history[-1].snapshot.equity:,.2f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Use cached Yahoo AAPL data."
    )
    args = parser.parse_args()

    if args.live:
        from quantlab.data import Instrument, get_market_data

        data = get_market_data(
            [Instrument("AAPL", "equity", "USD")],
            start_date="2020-01-01",
            end_date="2026-01-01",
        )
        bars = MarketBars.from_market_data(data)
        show(
            "Historical price-only AAPL example",
            BacktestEngine(costs=TradingCosts(fixed_commission=1, slippage_bps=5)).run(
                bars, BuyAndHold("AAPL", 10)
            ),
        )
        return

    dates = pd.date_range("2025-01-02", periods=4, freq="B")
    opens = pd.DataFrame(
        {"A": [90.0, 100.0, 110.0, 120.0], "B": [110.0, 100.0, 95.0, 90.0]}, index=dates
    )
    closes = pd.DataFrame(
        {"A": [95.0, 105.0, 115.0, 125.0], "B": [105.0, 98.0, 93.0, 85.0]}, index=dates
    )
    bars = MarketBars(opens, closes)
    buy = BacktestEngine().run(bars, BuyAndHold("A", 10))
    pair = BacktestEngine(costs=TradingCosts(fixed_commission=2)).run(
        bars, ScheduledPair()
    )
    assert buy.history[-1].snapshot.equity == 10250
    assert pair.history[-1].snapshot.equity == 10367
    show("Synthetic buy-and-hold", buy)
    show("Synthetic scheduled pair", pair)


if __name__ == "__main__":
    main()
