"""Return and risk-adjusted performance metrics (decimal units)"""

from __future__ import annotations

from math import expm1, log, sqrt
from typing import Any

import numpy as np
import pandas as pd

from quantlab.metrics._validation import (
    equity_values,
    frequency,
    periodic_rate,
    values,
)


def cumulative_return(equity: pd.Series[Any]) -> float:
    """Final equity divided by starting equity, minus one."""
    x = equity_values(equity)
    return float(x[-1] / x[0] - 1)


def periodic_returns(equity: pd.Series[Any]) -> pd.Series[float]:
    """Consecutive close returns, indexed by ending observation.

    Require strictly positive equity throughout. Do not fill missing values
    or compute misleading compounded returns after insolvency.
    """
    x = equity_values(equity)
    if (x <= 0).any():
        raise ValueError("Periodic returns require strictly positive equity.")
    result = x[1:] / x[:-1] - 1
    if not np.isfinite(result).all():
        raise ValueError("Return calculation overflowed.")
    return pd.Series(result, index=equity.index[1:], name="return")


def annualized_return(equity: pd.Series[Any], periods_per_year: int) -> float | None:
    """CAGR based on observed intervals, not calendar elapsed time."""
    n = frequency(periods_per_year)
    x = equity_values(equity)
    if len(x) < 2 or (x <= 0).any():
        return None
    return expm1((log(float(x[-1])) - log(float(x[0]))) * n / (len(x) - 1))


def annualized_volatility(
    returns: pd.Series[Any], periods_per_year: int
) -> float | None:
    """Sample standard deviation times square root of periods per year."""
    n = frequency(periods_per_year)
    x = values(returns)
    if len(x) < 2:
        return None
    return float(np.std(x, ddof=1) * sqrt(n))


def sharpe_ratio(
    returns: pd.Series[Any], periods_per_year: int, annual_risk_free_rate: float = 0.0
) -> float | None:
    """Annualized arithmetic excess return divided by sample volatility."""
    rf = periodic_rate(annual_risk_free_rate, periods_per_year)
    x = values(returns)
    if len(x) < 2 or np.all(x == x[0]):
        return None
    return float((np.mean(x) - rf) / np.std(x, ddof=1) * sqrt(periods_per_year))


def sortino_ratio(
    returns: pd.Series[Any], periods_per_year: int, annual_risk_free_rate: float = 0.0
) -> float | None:
    """Annualized mean excess return / downside RMS over ALL periods."""
    rf = periodic_rate(annual_risk_free_rate, periods_per_year)
    x = values(returns)
    if len(x) < 2:
        return None
    excess = x - rf
    downside = float(np.sqrt(np.mean(np.minimum(excess, 0.0) ** 2)))
    if downside == 0:
        return None
    return float(np.mean(excess) / downside * sqrt(periods_per_year))
