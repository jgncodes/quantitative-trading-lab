"""Evaluate deterministic long-short and buy-and-hold simulations offline."""

import json
from collections.abc import Mapping
from dataclasses import asdict

import pandas as pd

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.metrics.summary import summarize_backtest
from quantlab.strategies.base import StrategyContext


class ScheduledPair:
    """A scheduled accounting example, not a statistical trading strategy."""

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        if len(context.closes) == 1:
            return {"A": 25, "B": -25}
        if len(context.closes) == 2:
            return {}
        return None


class BuyAndHold:
    """A fixed-quantity baseline with the same execution assumptions."""

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        if len(context.closes) == 1:
            return {"A": 25}
        return None


def main() -> None:
    dates = pd.date_range("2025-01-02", periods=4, freq="B")
    opens = pd.DataFrame(
        {"A": [90., 100., 110., 120.], "B": [110., 100., 95., 90.]},
        index=dates,
    )
    closes = pd.DataFrame(
        {"A": [95., 105., 115., 125.], "B": [105., 98., 93., 85.]},
        index=dates,
    )
    bars = MarketBars(opens, closes)
    engine = BacktestEngine(costs=TradingCosts(fixed_commission=2))
    strategy = engine.run(bars, ScheduledPair())
    baseline = engine.run(bars, BuyAndHold())
    summary = summarize_backtest(
        strategy,
        periods_per_year=252,
        benchmark_equity=baseline.equity_frame()["equity"],
    )
    assert summary.final_equity == 10367
    assert summary.trading.commissions == 8
    assert summary.trading.closing_fills == 2
    print("Synthetic accounting example — not evidence of a trading edge.")
    print("Only three return intervals: annualized and tail metrics are illustrative.")
    print(json.dumps(asdict(summary), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
