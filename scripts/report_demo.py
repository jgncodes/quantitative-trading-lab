"""Generate a complete offline report from the Step 8 example."""

import argparse
from dataclasses import asdict
from pathlib import Path

import pandas as pd
from metrics_demo import BuyAndHold, ScheduledPair

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.visualization.reports import ReportMetadata, generate_report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results") / "step9_demo",
        help="New report directory (must not already exist).",
    )
    args = parser.parse_args()

    dates = pd.date_range("2025-01-02", periods=4, freq="B")
    opens = pd.DataFrame(
        {"A": [90.0, 100.0, 110.0, 120.0], "B": [110.0, 100.0, 95.0, 90.0]},
        index=dates,
    )
    closes = pd.DataFrame(
        {"A": [95.0, 105.0, 115.0, 125.0], "B": [105.0, 98.0, 93.0, 85.0]},
        index=dates,
    )
    bars = MarketBars(opens, closes)
    costs = TradingCosts(fixed_commission=2)
    engine = BacktestEngine(initial_cash=10_000, max_gross_leverage=1.0, costs=costs)
    result = engine.run(bars, ScheduledPair())
    benchmark = engine.run(bars, BuyAndHold())
    metadata = ReportMetadata(
        strategy_name="Scheduled long/short accounting example",
        parameters={
            "entry_targets": {"A": 25, "B": -25},
            "exit_targets": {},
            "entry_signal": "first close",
            "exit_signal": "second close",
            "benchmark_targets": {"A": 25},
            "max_gross_leverage": engine.max_gross_leverage,
            "costs": asdict(costs),
        },
        data_provenance={
            "source": "synthetic",
            "symbols": ["A", "B"],
            "frequency": "business-day",
            "currency": "USD (illustrative)",
            "fixture": "Step 8 metrics_demo.py",
            "retrieved_at": None,
        },
        assumptions={
            "execution": "signal close to next supplied session open",
            "marking": "session close",
            "price_basis": "synthetic price-only",
            "excluded": [
                "dividends and splits",
                "borrow fees and short availability",
                "financing and interest",
                "FX, liquidity and market impact",
            ],
            "caveat": "Three return intervals; not evidence of a trading edge.",
        },
        benchmark_name="Buy and hold A (25 units)",
    )
    summary = generate_report(
        result,
        args.output_dir,
        metadata=metadata,
        periods_per_year=252,
        benchmark_equity=benchmark.equity_frame()["equity"],
    )
    assert summary.final_equity == 10_367
    assert summary.trading.commissions == 8
    print("Synthetic accounting example, not evidence of a trading edge.")
    print(f"Final equity: USD {summary.final_equity:,.2f}")
    print(f"Cumulative return: {summary.cumulative_return:.2%}")
    print(f"Maximum drawdown: {summary.maximum_drawdown:.2%}")
    print(f"Report: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
