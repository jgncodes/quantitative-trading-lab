"""Reporting exports and integration tests using the real backtest engine."""

import json
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import pandas as pd
from PIL import Image

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.backtesting.results import BacktestResult
from quantlab.strategies.base import StrategyContext
from quantlab.visualization.exports import TRADE_COLUMNS, positions_frame, trades_frame
from quantlab.visualization.reports import ReportMetadata, generate_report


class Schedule:
    def __init__(self, targets: list[Mapping[str, float] | None]) -> None:
        self.targets = targets

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        return self.targets[len(context.closes) - 1]


def run_schedule(
    targets: list[Mapping[str, float] | None],
    prices: list[float] | None = None,
) -> BacktestResult:
    dates = pd.date_range("2025-01-02", periods=len(targets), freq="B")
    frame = pd.DataFrame(
        {"A": prices if prices is not None else 100.0, "B": 100.0}, index=dates
    )
    return BacktestEngine(costs=TradingCosts(fixed_commission=2)).run(
        MarketBars(frame, frame), Schedule(targets)
    )


class TestReportExports(TestCase):
    def test_fill_rows_are_signed_and_dated(self) -> None:
        result = run_schedule([{"A": 10, "B": -5}, {}, None])
        frame = trades_frame(result)
        self.assertEqual(tuple(frame.columns), TRADE_COLUMNS)
        self.assertEqual(frame["fill_id"].tolist(), [1, 2, 3, 4])
        self.assertEqual(frame["batch_id"].tolist(), [1, 1, 2, 2])
        self.assertEqual(frame["side"].tolist(), ["BUY", "SELL", "SELL", "BUY"])
        self.assertEqual(frame["quantity"].tolist(), [10, -5, -10, 5])
        self.assertTrue((frame["execution_at"] > frame["signal_at"]).all())
        self.assertEqual(frame["fee"].sum(), 8)
        self.assertEqual(frame["cash_after"].iloc[-1], 9992)

    def test_positions_follow_fills_not_signals(self) -> None:
        result = run_schedule([{"A": 10, "B": -5}, None, {}, None, None])
        frame = positions_frame(result)
        self.assertEqual(frame["A"].tolist(), [0, 10, 10, 0, 0])
        self.assertEqual(frame["B"].tolist(), [0, -5, -5, 0, 0])
        self.assertEqual(frame.index.name, "timestamp")
        self.assertEqual(
            frame.index.tolist(), [record.timestamp for record in result.history]
        )

    def test_partial_close_and_reversal(self) -> None:
        frame = positions_frame(
            run_schedule([{"A": 10}, {"A": 4}, {"A": -3}, {}, None])
        )
        self.assertEqual(frame["A"].tolist(), [0, 10, 4, -3, 0])

    def test_rejected_and_expired_targets_never_become_positions(self) -> None:
        result = run_schedule([{"A": 10}, {"A": 1_000_000, "B": 1}, {"A": 5}])
        self.assertEqual(
            [batch.status for batch in result.batches],
            ["filled", "rejected", "expired"],
        )
        frame = positions_frame(result)
        self.assertEqual(frame["A"].tolist(), [0, 10, 10])
        self.assertNotIn("B", frame.columns)
        self.assertEqual(len(trades_frame(result)), 1)

    def test_no_fills_preserve_dates_and_columns(self) -> None:
        result = run_schedule([None, {}, None])
        self.assertTrue(trades_frame(result).empty)
        self.assertEqual(tuple(trades_frame(result).columns), TRADE_COLUMNS)
        self.assertEqual(positions_frame(result).shape, (3, 0))

    def test_export_values_are_independent(self) -> None:
        result = run_schedule([{"A": 10}, None])
        trades = trades_frame(result)
        positions = positions_frame(result)
        trades.loc[0, "quantity"] = 1000
        positions.loc[:, "A"] = 1000
        self.assertEqual(trades_frame(result)["quantity"].iloc[0], 10)
        self.assertEqual(positions_frame(result)["A"].iloc[-1], 10)

    def test_missing_fill_date_is_rejected(self) -> None:
        result = run_schedule([{"A": 10}, None])
        batch = replace(result.batches[0], execution_at=None)
        with self.assertRaises(ValueError):
            trades_frame(replace(result, batches=(batch,)))

    def test_unrecorded_execution_date_is_rejected(self) -> None:
        result = run_schedule([{"A": 10}, None])
        batch = replace(result.batches[0], execution_at=pd.Timestamp("2020-01-01"))
        with self.assertRaises(ValueError):
            positions_frame(replace(result, batches=(batch,)))

    def test_empty_history_is_rejected(self) -> None:
        result = run_schedule([None])
        with self.assertRaises(ValueError):
            positions_frame(replace(result, history=()))


_METADATA = ReportMetadata(
    strategy_name="Scheduled pair",
    parameters={"entry": {"A": 10, "B": -5}, "commission": 2},
    data_provenance={"source": "synthetic", "symbols": ["A", "B"]},
    assumptions={"execution": "next supplied open", "borrow_fees": "not modeled"},
)


class TestReports(TestCase):
    def test_full_report_contents(self) -> None:
        result = run_schedule([{"A": 10, "B": -5}, {}, None], prices=[100, 100, 110])
        dates = [record.timestamp for record in result.history]
        benchmark = pd.Series([50.0, 51.0, 52.0], index=dates)
        metadata = replace(_METADATA, benchmark_name="Hold")
        with TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "report"
            summary = generate_report(
                result,
                output,
                metadata=metadata,
                periods_per_year=252,
                benchmark_equity=benchmark,
            )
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
            actual = {
                p.relative_to(output).as_posix()
                for p in output.rglob("*")
                if p.is_file()
            }
            self.assertEqual(actual, expected)
            for image in (output / "figures").glob("*.png"):
                with Image.open(image) as decoded:
                    self.assertEqual(decoded.format, "PNG")
                    self.assertGreater(decoded.width, 100)
                    self.assertGreater(decoded.height, 100)
                    decoded.verify()

            metrics = json.loads((output / "metrics.json").read_text(encoding="utf-8"))
            self.assertEqual(summary.final_equity, 10092)
            self.assertEqual(metrics["final_equity"], 10092)
            self.assertEqual(metrics["trading"]["commissions"], 8)
            self.assertAlmostEqual(metrics["benchmark"]["benchmark_return"], 0.04)

            saved = json.loads((output / "metadata.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["parameters"], metadata.parameters)
            self.assertEqual(saved["data_provenance"], metadata.data_provenance)
            self.assertEqual(saved["assumptions"], metadata.assumptions)
            self.assertEqual(saved["evaluation"]["periods_per_year"], 252)
            self.assertEqual(saved["evaluation"]["first_session"], dates[0].isoformat())
            self.assertEqual(saved["evaluation"]["last_session"], dates[-1].isoformat())
            self.assertEqual(saved["benchmark_name"], "Hold")
            self.assertEqual(saved["report_schema_version"], 1)
            self.assertIn("matplotlib", saved["versions"])

            equity = pd.read_csv(output / "equity.csv")
            trades = pd.read_csv(output / "trades.csv")
            positions = pd.read_csv(output / "positions.csv")
            self.assertEqual(equity["equity"].tolist(), [10000, 9996, 10092])
            self.assertEqual(equity["benchmark_equity"].tolist(), [50, 51, 52])
            self.assertTrue(pd.isna(equity["period_return"].iloc[0]))
            self.assertAlmostEqual(equity["drawdown"].iloc[1], -0.0004)
            self.assertEqual(len(trades), 4)
            self.assertEqual(trades["fee"].sum(), 8)
            self.assertEqual(positions["A"].tolist(), [0, 10, 0])
            self.assertEqual(positions["B"].tolist(), [0, -5, 0])

    def test_no_trades_and_one_session(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "report"
            generate_report(
                run_schedule([None]), output, metadata=_METADATA, periods_per_year=365
            )
            trades = pd.read_csv(output / "trades.csv")
            positions = pd.read_csv(output / "positions.csv")
            metrics = json.loads((output / "metrics.json").read_text(encoding="utf-8"))
            self.assertEqual(len(trades), 0)
            self.assertEqual(list(positions.columns), ["timestamp"])
            self.assertEqual(len(positions), 1)
            self.assertIsNone(metrics["annualized_return"])
            self.assertIsNone(metrics["benchmark"])

    def test_insolvency_suppresses_return_series(self) -> None:
        result = run_schedule([{"A": -50}, None, None], prices=[100, 100, 400])
        with TemporaryDirectory() as directory:
            output = Path(directory) / "report"
            summary = generate_report(
                result, output, metadata=_METADATA, periods_per_year=252
            )
            self.assertTrue(summary.insolvent)
            self.assertTrue(
                pd.read_csv(output / "equity.csv")["period_return"].isna().all()
            )
            self.assertGreater(summary.maximum_drawdown, 1)

    def test_existing_directory_is_not_overwritten(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory)
            marker = output / "metrics.json"
            marker.write_text("keep me", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                generate_report(
                    run_schedule([None]),
                    output,
                    metadata=_METADATA,
                    periods_per_year=252,
                )
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep me")

    def test_invalid_inputs_fail_before_creating_output(self) -> None:
        result = run_schedule([None, None])
        invalid_metadata = [
            replace(_METADATA, strategy_name=" "),
            replace(_METADATA, data_provenance={}),
            replace(_METADATA, assumptions={}),
            replace(_METADATA, benchmark_name="missing benchmark"),
            replace(_METADATA, parameters={"bad": float("nan")}),
            replace(_METADATA, parameters={"bad": object()}),
        ]
        with TemporaryDirectory() as directory:
            output = Path(directory) / "report"
            for metadata in invalid_metadata:
                with self.subTest(metadata=metadata):
                    with self.assertRaises((ValueError, TypeError)):
                        generate_report(
                            result, output, metadata=metadata, periods_per_year=252
                        )
                    self.assertFalse(output.exists())

    def test_invalid_benchmark_is_rejected(self) -> None:
        result = run_schedule([None, None])
        benchmark = pd.Series(
            [100.0, 101.0], index=pd.date_range("2024-01-01", periods=2)
        )
        with TemporaryDirectory() as directory:
            output = Path(directory) / "report"
            for metadata in (_METADATA, replace(_METADATA, benchmark_name="Hold")):
                with self.subTest(metadata=metadata):
                    with self.assertRaises(ValueError):
                        generate_report(
                            result,
                            output,
                            metadata=metadata,
                            periods_per_year=252,
                            benchmark_equity=benchmark,
                        )
                    self.assertFalse(output.exists())
