"""A common evaluation record consumed by all strategy projects"""

from __future__ import annotations

from dataclasses import dataclass
from math import isclose
from typing import Any

import pandas as pd

from quantlab.backtesting._validation import finite
from quantlab.backtesting.results import BacktestResult
from quantlab.metrics._validation import frequency, periodic_rate
from quantlab.metrics.benchmark import BenchmarkMetrics, compare_benchmark
from quantlab.metrics.performance import (
    annualized_return,
    annualized_volatility,
    cumulative_return,
    periodic_returns,
    sharpe_ratio,
    sortino_ratio,
)
from quantlab.metrics.risk import (
    calmar_ratio,
    conditional_value_at_risk,
    maximum_drawdown,
    value_at_risk,
)
from quantlab.metrics.trading import TradingMetrics, trade_metrics


@dataclass(frozen=True, slots=True)
class PerformanceSummary:
    """All return/risk ratios use decimals; undefined quantities are None."""

    periods_per_year: int
    annual_risk_free_rate: float
    confidence: float
    observations: int
    initial_equity: float
    final_equity: float
    net_pnl: float
    cumulative_return: float
    annualized_return: float | None
    annualized_volatility: float | None
    sharpe_ratio: float | None
    sortino_ratio: float | None
    maximum_drawdown: float
    calmar_ratio: float | None
    value_at_risk: float | None
    conditional_value_at_risk: float | None
    insolvent: bool
    trading: TradingMetrics
    benchmark: BenchmarkMetrics | None


def summarize_backtest(
    result: BacktestResult,
    *,
    periods_per_year: int,
    annual_risk_free_rate: float = 0.0,
    confidence: float = 0.95,
    benchmark_equity: pd.Series[Any] | None = None,
) -> PerformanceSummary:
    """Evaluate a Step 7 result without altering it or downloading data."""
    n = frequency(periods_per_year)
    periodic_rate(annual_risk_free_rate, n)
    level = finite(confidence, "confidence")
    if not 0 < level < 1:
        raise ValueError("confidence must be strictly between zero and one.")
    if not result.history:
        raise ValueError("Backtest must contain valuation history.")
    equity = pd.Series(
        [record.snapshot.equity for record in result.history],
        index=pd.DatetimeIndex([record.timestamp for record in result.history]),
        dtype=float,
        name="equity",
    )
    initial, final = float(equity.iloc[0]), float(equity.iloc[-1])
    if not isclose(initial, result.initial_cash, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError(
            "First close equity must equal initial cash under Step 7 timing."
        )
    total = cumulative_return(equity)
    insolvent = bool((equity <= 0).any())
    vol = sharpe = sortino = var = cvar = None
    if not insolvent and len(equity) >= 3:
        returns = periodic_returns(equity)
        vol = annualized_volatility(returns, n)
        sharpe = sharpe_ratio(returns, n, annual_risk_free_rate)
        sortino = sortino_ratio(returns, n, annual_risk_free_rate)
        var = value_at_risk(returns, level)
        cvar = conditional_value_at_risk(returns, level)
    benchmark = (
        compare_benchmark(equity, benchmark_equity, n, annual_risk_free_rate)
        if benchmark_equity is not None
        else None
    )
    return PerformanceSummary(
        periods_per_year=n,
        annual_risk_free_rate=annual_risk_free_rate,
        confidence=level,
        observations=len(equity),
        initial_equity=initial,
        final_equity=final,
        net_pnl=final - initial,
        cumulative_return=total,
        annualized_return=annualized_return(equity, n),
        annualized_volatility=vol,
        sharpe_ratio=sharpe,
        sortino_ratio=sortino,
        maximum_drawdown=maximum_drawdown(equity),
        calmar_ratio=calmar_ratio(equity, n),
        value_at_risk=var,
        conditional_value_at_risk=cvar,
        insolvent=insolvent,
        trading=trade_metrics(result),
        benchmark=benchmark,
    )
