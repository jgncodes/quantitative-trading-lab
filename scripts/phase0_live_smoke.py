"""Explicit, small yfinance smoke test with separate equity/crypto reports."""

import argparse
import json
from collections.abc import Mapping
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.data.cache import get_market_data
from quantlab.data.schema import Instrument
from quantlab.data.validation import validate_market_data
from quantlab.strategies.base import StrategyContext
from quantlab.visualization.reports import ReportMetadata, generate_report


class BuyAndHold:
    """One small fixed target at the first close; then hold."""

    def __init__(self, symbol: str, quantity: float) -> None:
        self.symbol = symbol
        self.quantity = quantity

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        if len(context.closes) == 1:
            return {self.symbol: self.quantity}
        return None


def run_live_smoke(output: Path, start_date: str, end_date: str) -> None:
    """Manual network check; new run directory prevents stale cache/report reuse."""
    output.mkdir(parents=True, exist_ok=False)
    cases = (
        ("equity", "AAPL", 1.0, 252),
        ("crypto", "BTC-USD", 0.01, 365),
    )
    costs = TradingCosts(fixed_commission=1.0, slippage_bps=5.0)
    engine = BacktestEngine(initial_cash=10_000, costs=costs)

    for asset_class, symbol, quantity, frequency in cases:
        case_dir = output / asset_class
        cache = case_dir / "cache"
        instruments = [Instrument(symbol, asset_class, "USD")]
        fresh = get_market_data(instruments, start_date, end_date, cache_dir=cache)
        validate_market_data(fresh)
        cached = get_market_data(instruments, start_date, end_date, cache_dir=cache)
        pd.testing.assert_frame_equal(fresh, cached)
        bars = MarketBars.from_market_data(cached)
        if len(bars.closes) < 2:
            raise ValueError(f"{symbol}: at least two observed sessions are required.")

        result = engine.run(bars, BuyAndHold(symbol, quantity))
        if len(result.batches) != 1 or result.batches[0].status != "filled":
            raise RuntimeError(f"{symbol}: the smoke-test entry was not filled.")

        (manifest_path,) = cache.glob("*.json")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        report = generate_report(
            result,
            case_dir / "report",
            metadata=ReportMetadata(
                strategy_name=f"Historical price-only smoke test: {symbol}",
                parameters={
                    "quantity": quantity,
                    "costs": asdict(costs),
                    "max_gross_leverage": engine.max_gross_leverage,
                },
                data_provenance={
                    "source": "yfinance",
                    "cache_manifest": manifest,
                    "cache_manifest_file": manifest_path.name,
                },
                assumptions={
                    "currency": "USD",
                    "execution": "first close signal, next supplied open",
                    "marking": "session close",
                    "price_basis": "Yahoo-reported OHLC; auto_adjust=False",
                    "excluded": [
                        "dividend/split event accounting",
                        "borrow fees/availability",
                        "financing, FX, liquidity and market impact",
                    ],
                    "calendar": "observed sessions, no full exchange-calendar validation",
                    "purpose": (
                        "connectivity and integration smoke test; not a trading recommendation"
                    ),
                },
            ),
            periods_per_year=frequency,
        )
        if report.trading.fills != 1 or report.observations != len(bars.closes):
            raise RuntimeError(f"{symbol}: report did not reconcile with the backtest.")
        print(
            f"{symbol}: {report.observations} observed sessions, "
            f"{report.trading.fills} fill, final equity {report.final_equity:.2f}, "
            f"report {case_dir / 'report'}"
        )

    print(
        "Both historical smoke tests completed. Results are not performance evidence."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Allow Yahoo Finance requests."
    )
    parser.add_argument(
        "--start-date", default="2025-01-02", help="Inclusive start date."
    )
    parser.add_argument("--end-date", default="2025-02-01", help="Exclusive end date.")
    parser.add_argument("--output-dir", type=Path, default=Path("results/phase0_live"))
    args = parser.parse_args()
    if not args.live:
        parser.error("Network use requires --live (not part of automated CI).")
    run_live_smoke(args.output_dir, args.start_date, args.end_date)


if __name__ == "__main__":
    main()
