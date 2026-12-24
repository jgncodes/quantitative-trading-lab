"""Deterministic Phase 0 integration checks; never access the network."""

import hashlib
import json
import runpy
from collections.abc import Mapping
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from math import sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import call, patch

import numpy as np
import pandas as pd
from PIL import Image

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.data.cache import CacheError, get_market_data
from quantlab.data.preprocessing import align_prices, normalize_market_data
from quantlab.data.schema import Instrument
from quantlab.data.validation import validate_market_data
from quantlab.statistics.correlation import correlation_matrix
from quantlab.statistics.returns import simple_returns
from quantlab.statistics.rolling import z_score
from quantlab.strategies.base import StrategyContext
from quantlab.visualization.reports import ReportMetadata, generate_report

START = "2025-01-02"
END = "2025-01-08"
INSTRUMENTS = (Instrument("A", "equity", "USD"), Instrument("B", "equity", "USD"))


def _raw_bars(
    dates: pd.DatetimeIndex, opens: list[float], closes: list[float]
) -> pd.DataFrame:
    """Yahoo-shaped synthetic observations, deliberately different adjusted closes."""
    return pd.DataFrame(
        {
            "Open": opens,
            "High": np.maximum(opens, closes) + 1,
            "Low": np.minimum(opens, closes) - 1,
            "Close": closes,
            "Adj Close": np.asarray(closes) * 0.9,
            "Volume": 1000,
        },
        index=dates,
    )


def _fixture() -> dict[str, pd.DataFrame]:
    dates = pd.date_range(START, periods=4, freq="B").as_unit("s")
    return {
        "A": _raw_bars(dates, [90, 100, 110, 120], [90, 95, 115, 125]),
        "B": _raw_bars(dates, [110, 100, 90, 85], [105, 102, 85, 80]),
    }


class _ScheduledPair:
    """Fixed schedule deliberately chosen for accounting verification, not alpha."""

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        if len(context.closes) == 1:
            return {"A": 25.0, "B": -25.0}
        if len(context.closes) == 2:
            return {}
        return None


class _BuyAndHold:
    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        if len(context.closes) == 1:
            return {"A": 25.0}
        return None


class _ThresholdProbe:
    """A causal price-dependent probe, not a researched trading strategy."""

    def __init__(self) -> None:
        self.observed: list[pd.DataFrame] = []

    def on_close(self, context: StrategyContext) -> Mapping[str, float]:
        self.observed.append(context.closes.copy())
        return {"A": 10.0} if float(context.closes["A"].iloc[-1]) >= 95 else {}


class TestPhase0Pipeline(TestCase):
    def test_mocked_provider_cache_to_report(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            cache_dir = root / "cache"
            # Replace only the provider-facing loader; actual cache, Parquet,
            # validation, portfolio, engine, summary and report code runs.
            with patch(
                "quantlab.data.cache.load_historical_data", return_value=_fixture()
            ) as loader:
                fresh = get_market_data(INSTRUMENTS, START, END, cache_dir=cache_dir)
                cached = get_market_data(
                    tuple(reversed(INSTRUMENTS)), START, END, cache_dir=cache_dir
                )
                loader.assert_called_once_with(["A", "B"], START, END)
            pd.testing.assert_frame_equal(fresh, cached)
            self.assertEqual(str(fresh["timestamp"].dtype), "datetime64[ns]")
            validate_market_data(cached)
            self.assertEqual(len(cached), 8)
            (manifest_path,) = cache_dir.glob("*.json")
            (parquet_path,) = cache_dir.glob("*.parquet")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["rows"], 8)
            self.assertEqual(
                manifest["sha256"],
                hashlib.sha256(parquet_path.read_bytes()).hexdigest(),
            )
            self.assertFalse(manifest["request"]["auto_adjust"])
            self.assertFalse(manifest["request"]["actions"])

            bars = MarketBars.from_market_data(cached)
            closes = align_prices(cached, field="close")
            pd.testing.assert_frame_equal(bars.closes, closes)
            self.assertEqual(float(bars.opens["A"].iloc[1]), 100.0)
            self.assertNotEqual(
                float(align_prices(cached)["A"].iloc[1]),
                float(bars.closes["A"].iloc[1]),
            )

            engine = BacktestEngine(
                initial_cash=10_000,
                costs=TradingCosts(fixed_commission=2, slippage_bps=100),
            )
            result = engine.run(bars, _ScheduledPair())
            benchmark = engine.run(bars, _BuyAndHold())
            # Both runs start with fresh cash. Fees are charged once; adverse
            # 1% slippage is already embedded in the four fill prices.
            np.testing.assert_allclose(
                result.equity_frame()["equity"],
                [10000, 9771, 10392, 10392],
                rtol=0,
                atol=1e-8,
            )
            np.testing.assert_allclose(
                benchmark.equity_frame()["equity"],
                [10000, 9848, 10348, 10598],
                rtol=0,
                atol=1e-8,
            )
            self.assertAlmostEqual(result.history[1].snapshot.cash, 9946)
            self.assertAlmostEqual(result.history[1].snapshot.unrealized_pnl, -225)
            self.assertAlmostEqual(result.history[-1].snapshot.realized_pnl, 400)
            self.assertAlmostEqual(result.history[-1].snapshot.holdings_value, 0)
            for record in result.history:
                snapshot = record.snapshot
                self.assertAlmostEqual(
                    snapshot.cash + snapshot.holdings_value, snapshot.equity
                )
                self.assertAlmostEqual(
                    10_000
                    + snapshot.realized_pnl
                    + snapshot.unrealized_pnl
                    - snapshot.total_fees,
                    snapshot.equity,
                )
            for batch, signal, execution in zip(
                result.batches,
                bars.closes.index[:2],
                bars.closes.index[1:3],
                strict=True,
            ):
                self.assertEqual(batch.status, "filled")
                self.assertEqual(batch.signal_at, signal)
                self.assertEqual(batch.execution_at, execution)
            self.assertEqual(benchmark.batches[0].status, "filled")
            self.assertEqual(len(benchmark.batches), 1)

            output = root / "report"
            summary = generate_report(
                result,
                output,
                metadata=ReportMetadata(
                    strategy_name="Synthetic scheduled long/short",
                    parameters={
                        "long": 25,
                        "short": -25,
                        "slippage_bps": 100,
                        "fixed_fee": 2,
                    },
                    data_provenance={
                        "source": "synthetic (mocked loader; no Yahoo request)",
                        "cache_manifest": manifest,
                    },
                    assumptions={
                        "execution": "next supplied open",
                        "price_basis": "synthetic reported OHLC",
                        "borrow_fees": "not modeled",
                        "currency": "USD",
                    },
                    benchmark_name="Buy and hold A (25 shares)",
                ),
                periods_per_year=252,
                benchmark_equity=benchmark.equity_frame()["equity"],
            )
            self.assertAlmostEqual(summary.final_equity, 10392)
            self.assertAlmostEqual(summary.cumulative_return, 0.0392)
            self.assertAlmostEqual(summary.maximum_drawdown, 0.0229)
            self.assertAlmostEqual(summary.trading.commissions, 8)
            self.assertAlmostEqual(summary.trading.slippage, 100)
            self.assertAlmostEqual(summary.trading.total_execution_cost, 108)
            self.assertEqual(summary.trading.fills, 4)
            self.assertEqual(summary.trading.closing_fills, 2)
            self.assertIsNotNone(summary.benchmark)
            if summary.benchmark is not None:
                self.assertAlmostEqual(summary.benchmark.benchmark_return, 0.0598)
                self.assertAlmostEqual(summary.benchmark.excess_total_return, -0.0206)

            expected = {
                "metrics.json",
                "metadata.json",
                "equity.csv",
                "trades.csv",
                "positions.csv",
                "figures/equity.png",
                "figures/drawdown.png",
                "figures/returns.png",
                "figures/positions.png",
            }
            self.assertEqual(
                {
                    p.relative_to(output).as_posix()
                    for p in output.rglob("*")
                    if p.is_file()
                },
                expected,
            )
            trades = pd.read_csv(
                output / "trades.csv", parse_dates=["signal_at", "execution_at"]
            )
            self.assertEqual(trades["quantity"].tolist(), [25, -25, -25, 25])
            np.testing.assert_allclose(trades["price"], [101, 99, 108.9, 90.9])
            self.assertTrue((trades["execution_at"] > trades["signal_at"]).all())
            self.assertAlmostEqual(float(trades["fee"].sum()), 8)
            positions = pd.read_csv(output / "positions.csv")
            self.assertEqual(positions["A"].tolist(), [0, 25, 0, 0])
            self.assertEqual(positions["B"].tolist(), [0, -25, 0, 0])
            equity = pd.read_csv(output / "equity.csv")
            np.testing.assert_allclose(equity["equity"], [10000, 9771, 10392, 10392])
            self.assertTrue(pd.isna(equity["period_return"].iloc[0]))
            self.assertAlmostEqual(float(equity["drawdown"].iloc[1]), -0.0229)
            metrics = json.loads((output / "metrics.json").read_text(encoding="utf-8"))
            self.assertAlmostEqual(metrics["net_pnl"], 392)
            metadata = json.loads(
                (output / "metadata.json").read_text(encoding="utf-8")
            )
            self.assertEqual(metadata["data_provenance"]["cache_manifest"], manifest)
            for name in ("equity", "drawdown", "returns", "positions"):
                with Image.open(output / "figures" / f"{name}.png") as image:
                    self.assertEqual(image.format, "PNG")
                    image.verify()

    def test_statistics_preserve_real_observations_and_causality(self) -> None:
        data = normalize_market_data(_fixture(), INSTRUMENTS)
        closes = align_prices(data, field="close")
        returns = simple_returns(closes)
        self.assertTrue(returns.iloc[0].isna().all())
        self.assertAlmostEqual(float(returns["A"].iloc[1]), 95 / 90 - 1)
        correlation = correlation_matrix(returns)
        self.assertAlmostEqual(float(correlation.loc["A", "A"]), 1.0)
        self.assertAlmostEqual(
            float(correlation.loc["A", "B"]), float(correlation.loc["B", "A"])
        )
        scores = z_score(closes["A"], 2, lag=1)
        self.assertTrue(scores.iloc[:2].isna().all())
        # Third close 115, prior closes 90 and 95; sample standard deviation.
        self.assertAlmostEqual(float(scores.iloc[2]), (115 - 92.5) / sqrt(12.5))
        changed = closes["A"].copy()
        changed.iloc[-1] = 1000.0
        pd.testing.assert_series_equal(
            scores.iloc[:3], z_score(changed, 2, lag=1).iloc[:3]
        )

    def test_future_price_change_cannot_change_earlier_decision_or_fill(self) -> None:
        raw = _fixture()
        bars = MarketBars.from_market_data(normalize_market_data(raw, INSTRUMENTS))
        original = _ThresholdProbe()
        result = BacktestEngine().run(bars, original)

        changed = _fixture()
        changed["A"].loc[bars.closes.index[-1], ["High", "Close", "Adj Close"]] = [
            501.0,
            500.0,
            450.0,
        ]
        changed_bars = MarketBars.from_market_data(
            normalize_market_data(changed, INSTRUMENTS)
        )
        revised = _ThresholdProbe()
        revised_result = BacktestEngine().run(changed_bars, revised)

        for i, observed in enumerate(original.observed):
            pd.testing.assert_frame_equal(observed, bars.closes.iloc[: i + 1])
        self.assertEqual(result.history[:3], revised_result.history[:3])
        self.assertEqual(result.batches[:3], revised_result.batches[:3])
        filled = [batch for batch in result.batches if batch.status == "filled"]
        self.assertEqual(len(filled), 1)
        self.assertEqual(filled[0].signal_at, bars.closes.index[1])
        self.assertEqual(filled[0].execution_at, bars.closes.index[2])
        self.assertAlmostEqual(filled[0].trades[0].fill.price, 110)
        self.assertNotEqual(
            result.history[-1].snapshot.equity,
            revised_result.history[-1].snapshot.equity,
        )

    def test_mixed_calendars_align_for_research_but_cannot_backtest_together(
        self,
    ) -> None:
        stock_dates = pd.DatetimeIndex(["2025-01-03", "2025-01-06"])
        crypto_dates = pd.date_range("2025-01-03", periods=4)
        raw = {
            "A": _raw_bars(stock_dates, [100, 101], [101, 102]),
            "BTC-USD": _raw_bars(
                crypto_dates, [200, 201, 202, 203], [201, 202, 203, 204]
            ),
        }
        data = normalize_market_data(
            raw, [INSTRUMENTS[0], Instrument("BTC-USD", "crypto", "USD")]
        )
        union = align_prices(data, field="close", join="outer")
        intersection = align_prices(data, field="close", join="inner")
        self.assertEqual(len(union), 4)
        self.assertEqual(len(intersection), 2)
        self.assertTrue(pd.isna(union.loc[pd.Timestamp("2025-01-04"), "A"]))
        with self.assertRaisesRegex(ValueError, "calendar"):
            MarketBars.from_market_data(data)

    def test_missing_session_or_open_fails_before_execution(self) -> None:
        for variant in ("missing_session", "missing_open"):
            with self.subTest(variant=variant):
                raw = _fixture()
                if variant == "missing_session":
                    raw["B"] = raw["B"].iloc[1:]
                else:
                    raw["B"] = raw["B"].drop(columns=["Open"])
                data = normalize_market_data(raw, INSTRUMENTS)
                with self.assertRaises(ValueError):
                    MarketBars.from_market_data(data)

    def test_corrupt_cache_cannot_silently_feed_a_backtest(self) -> None:
        with TemporaryDirectory() as directory:
            cache = Path(directory)
            with patch(
                "quantlab.data.cache.load_historical_data", return_value=_fixture()
            ) as loader:
                get_market_data(INSTRUMENTS, START, END, cache_dir=cache)
                (parquet_path,) = cache.glob("*.parquet")
                with parquet_path.open("ab") as stream:
                    stream.write(b"corruption")
                with self.assertRaises(CacheError):
                    get_market_data(INSTRUMENTS, START, END, cache_dir=cache)
                loader.assert_called_once()

    def test_live_smoke_script_is_exercised_with_mocked_provider(self) -> None:
        script = (
            Path(__file__).resolve().parents[2] / "scripts" / "phase0_live_smoke.py"
        )
        namespace = runpy.run_path(str(script))
        equity_dates = pd.DatetimeIndex(["2025-01-02", "2025-01-03", "2025-01-06"])
        crypto_dates = pd.date_range("2025-01-02", periods=4)
        responses = [
            {"AAPL": _raw_bars(equity_dates, [100, 101, 102], [101, 102, 103])},
            {
                "BTC-USD": _raw_bars(
                    crypto_dates, [200, 201, 202, 203], [201, 202, 203, 204]
                )
            },
        ]
        with TemporaryDirectory() as directory:
            output = Path(directory) / "smoke"
            console = StringIO()
            with (
                patch(
                    "quantlab.data.cache.load_historical_data", side_effect=responses
                ) as loader,
                redirect_stdout(console),
            ):
                namespace["run_live_smoke"](output, START, END)
            self.assertEqual(
                loader.call_args_list,
                [call(["AAPL"], START, END), call(["BTC-USD"], START, END)],
            )
            self.assertIn("Both historical smoke tests completed", console.getvalue())
            for kind, observations, frequency in (
                ("equity", 3, 252),
                ("crypto", 4, 365),
            ):
                report = output / kind / "report"
                metrics = json.loads(
                    (report / "metrics.json").read_text(encoding="utf-8")
                )
                self.assertEqual(metrics["observations"], observations)
                self.assertEqual(metrics["periods_per_year"], frequency)
                self.assertEqual(metrics["trading"]["fills"], 1)
                self.assertEqual(len(list(report.rglob("*.png"))), 4)

    def test_live_smoke_requires_explicit_network_opt_in(self) -> None:
        script = (
            Path(__file__).resolve().parents[2] / "scripts" / "phase0_live_smoke.py"
        )
        with TemporaryDirectory() as directory:
            output = Path(directory) / "smoke"
            with (
                patch("sys.argv", [str(script), "--output-dir", str(output)]),
                patch("quantlab.data.cache.load_historical_data") as loader,
                redirect_stderr(StringIO()),
                self.assertRaises(SystemExit) as raised,
            ):
                runpy.run_path(str(script), run_name="__main__")
            self.assertEqual(raised.exception.code, 2)
            loader.assert_not_called()
            self.assertFalse(output.exists())
