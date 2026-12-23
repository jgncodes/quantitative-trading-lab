"""Standard report artifact generation for completed historical simulations."""

from __future__ import annotations

import json
import platform
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pandas as pd

from quantlab.backtesting.results import BacktestResult
from quantlab.metrics.performance import periodic_returns
from quantlab.metrics.risk import drawdown_series
from quantlab.metrics.summary import PerformanceSummary, summarize_backtest
from quantlab.visualization.exports import positions_frame, trades_frame
from quantlab.visualization.plots import (
    drawdown_plot,
    equity_plot,
    positions_plot,
    returns_plot,
)


@dataclass(frozen=True, slots=True)
class ReportMetadata:
    """Caller-supplied JSON-compatible experiment and data details."""

    strategy_name: str
    parameters: Mapping[str, Any]
    data_provenance: Mapping[str, Any]
    assumptions: Mapping[str, Any]
    benchmark_name: str | None = None


def _json_text(value: object) -> str:
    """Strict JSON: undefined metrics use null, not nonstandard NaN/Infinity."""
    return json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"


def generate_report(
    result: BacktestResult,
    output_dir: str | Path,
    *,
    metadata: ReportMetadata,
    periods_per_year: int,
    annual_risk_free_rate: float = 0.0,
    confidence: float = 0.95,
    benchmark_equity: pd.Series[Any] | None = None,
) -> PerformanceSummary:
    """Write a report to a new directory and return the Step 8 summary.

    Existing directories are deliberately refused to prevent stale or
    overwritten experiments. The metadata file is written last; if an I/O
    error interrupts writing, inspect/remove the incomplete run before retrying.
    """
    if not metadata.strategy_name.strip():
        raise ValueError("Supply a strategy name.")
    if not metadata.data_provenance or not metadata.assumptions:
        raise ValueError("Supply data provenance and simulation assumptions.")
    if (benchmark_equity is None) != (metadata.benchmark_name is None):
        raise ValueError("Supply both benchmark equity and its name, or neither.")
    if metadata.benchmark_name is not None and not metadata.benchmark_name.strip():
        raise ValueError("Benchmark name must not be empty.")

    summary = summarize_backtest(
        result,
        periods_per_year=periods_per_year,
        annual_risk_free_rate=annual_risk_free_rate,
        confidence=confidence,
        benchmark_equity=benchmark_equity,
    )
    equity = result.equity_frame()
    series = equity["equity"]
    equity["drawdown"] = drawdown_series(series)
    # First close has no return interval. Suppress returns if ever insolvent.
    equity["period_return"] = (
        np.nan if summary.insolvent else periodic_returns(series).reindex(equity.index)
    )
    if benchmark_equity is not None:
        equity["benchmark_equity"] = benchmark_equity

    trades = trades_frame(result)
    positions = positions_frame(result)
    metrics_json = _json_text(asdict(summary))
    metadata_json = _json_text(
        {
            "report_schema_version": 1,
            "strategy_name": metadata.strategy_name,
            "parameters": dict(metadata.parameters),
            "data_provenance": dict(metadata.data_provenance),
            "assumptions": dict(metadata.assumptions),
            "benchmark_name": metadata.benchmark_name,
            "evaluation": {
                "initial_cash": result.initial_cash,
                "first_session": result.history[0].timestamp.isoformat(),
                "last_session": result.history[-1].timestamp.isoformat(),
                "observations": summary.observations,
                "periods_per_year": periods_per_year,
                "annual_risk_free_rate": annual_risk_free_rate,
                "confidence": confidence,
            },
            "versions": {
                "python": platform.python_version(),
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "matplotlib": matplotlib.__version__,
            },
        }
    )

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=False)
    figures = output / "figures"
    figures.mkdir()
    (output / "metrics.json").write_text(metrics_json, encoding="utf-8")
    equity.to_csv(output / "equity.csv", index_label="timestamp")
    trades.to_csv(output / "trades.csv", index=False)
    positions.to_csv(output / "positions.csv", index_label="timestamp")

    for filename, figure in (
        (
            "equity.png",
            equity_plot(
                series,
                benchmark_equity,
                benchmark_name=metadata.benchmark_name or "Benchmark",
            ),
        ),
        ("drawdown.png", drawdown_plot(series)),
        ("returns.png", returns_plot(series)),
        ("positions.png", positions_plot(positions, trades)),
    ):
        figure.savefig(figures / filename, dpi=140)
        figure.clear()

    (output / "metadata.json").write_text(metadata_json, encoding="utf-8")
    return summary
