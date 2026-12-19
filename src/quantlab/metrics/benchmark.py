"""Strictly aligned return comparison against a benchmark."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from quantlab.metrics._validation import periodic_rate, values
from quantlab.metrics.performance import cumulative_return, periodic_returns


@dataclass(frozen=True, slots=True)
class BenchmarkMetrics:
    """Return difference, market beta and arithmetic annualized CAPM alpha."""

    benchmark_return: float
    excess_total_return: float
    alpha: float | None
    beta: float | None


def alpha_beta(
    returns: pd.Series[Any],
    benchmark_returns: pd.Series[Any],
    periods_per_year: int,
    annual_risk_free_rate: float = 0.0,
) -> tuple[float | None, float | None]:
    """Return (annualized arithmetic excess-return intercept, beta)."""
    rf = periodic_rate(annual_risk_free_rate, periods_per_year)
    x, y = values(returns), values(benchmark_returns)
    if not returns.index.equals(benchmark_returns.index):
        raise ValueError("Portfolio and benchmark return indexes must match exactly.")
    if len(y) < 2 or np.all(y == y[0]):
        return None, None
    beta = float(np.cov(x, y, ddof=1)[0, 1] / np.var(y, ddof=1))
    alpha = float((np.mean(x - rf) - beta * np.mean(y - rf)) * periods_per_year)
    return alpha, beta


def compare_benchmark(
    equity: pd.Series[Any],
    benchmark_equity: pd.Series[Any],
    periods_per_year: int,
    annual_risk_free_rate: float = 0.0,
) -> BenchmarkMetrics:
    """Compare paths using exactly the same valuation dates and return basis."""
    periodic_rate(annual_risk_free_rate, periods_per_year)
    if not equity.index.equals(benchmark_equity.index):
        raise ValueError(
            "Portfolio and benchmark valuation indexes must match exactly."
        )
    total = cumulative_return(equity)
    benchmark_total = cumulative_return(benchmark_equity)
    bench = periodic_returns(benchmark_equity)
    alpha = beta = None
    if len(equity) >= 3 and (equity > 0).all():
        alpha, beta = alpha_beta(
            periodic_returns(equity), bench, periods_per_year, annual_risk_free_rate
        )
    return BenchmarkMetrics(benchmark_total, total - benchmark_total, alpha, beta)
