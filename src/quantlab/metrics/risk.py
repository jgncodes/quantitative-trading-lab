"""Drawdown and historical downside risk metrics"""

from __future__ import annotations

from math import floor
from typing import Any

import numpy as np
import pandas as pd

from quantlab.backtesting._validation import finite
from quantlab.metrics._validation import equity_values, frequency, values
from quantlab.metrics.performance import annualized_return


def drawdown_series(equity: pd.Series[Any]) -> pd.Series[float]:
    """Nonpositive relative loss from the running high-water mark."""
    x = equity_values(equity)
    return pd.Series(
        x / np.maximum.accumulate(x) - 1, index=equity.index, name="drawdown"
    )


def maximum_drawdown(equity: pd.Series[Any]) -> float:
    """Maximum peak-to-trough decline as a nonnegative magnitude."""
    return max(0.0, -float(drawdown_series(equity).min()))


def calmar_ratio(equity: pd.Series[Any], periods_per_year: int) -> float | None:
    """CAGR divided by maximum drawdown over the same sample."""
    growth = annualized_return(equity, frequency(periods_per_year))
    drawdown = maximum_drawdown(equity)
    if growth is None or drawdown == 0:
        return None
    return growth / drawdown


def _losses(
    returns: pd.Series[Any], confidence: float
) -> tuple[np.ndarray[Any, np.dtype[np.float64]], float]:
    level = finite(confidence, "confidence")
    if not 0 < level < 1:
        raise ValueError("confidence must be strictly between zero and one.")
    return np.sort(-values(returns))[::-1], level


def value_at_risk(returns: pd.Series[Any], confidence: float = 0.95) -> float | None:
    """Historical loss quantile (inverse empirical CDF, no interpolation)."""
    losses, level = _losses(returns, confidence)
    if len(losses) < 2:
        return None
    return float(np.quantile(losses, level, method="inverted_cdf"))


def conditional_value_at_risk(
    returns: pd.Series[Any], confidence: float = 0.95
) -> float | None:
    """Expected shortfall of empirical losses, fractional boundary mass.

    Average the worst (1-confidence) probability mass, not all observations
    tied at VaR. Can be negative if even the worst outcomes are gains.
    """
    losses, level = _losses(returns, confidence)
    if len(losses) < 2:
        return None
    mass = len(losses) * (1 - level)
    whole = floor(mass)
    fraction = mass - whole
    weighted = float(losses[:whole].sum())
    if fraction and whole < len(losses):
        weighted += fraction * float(losses[whole])
    return weighted / mass
