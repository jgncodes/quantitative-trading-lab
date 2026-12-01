"""Volatility estimates with explicit annualization conventions"""

from __future__ import annotations

from math import sqrt
from typing import Any

import pandas as pd

from quantlab.statistics._validation import TimeSeries, as_frame, integer, restore
from quantlab.statistics.rolling import rolling_std


def annualized_volatility(
    returns: pd.Series[Any], *, periods_per_year: int, ddof: int = 1
) -> float:
    """Annualize sample volatility of available returns; reject short samples"""
    if not isinstance(returns, pd.Series):
        raise ValueError("annualized_volatility requires a single Series.")

    integer(periods_per_year, "periods_per_year")
    integer(ddof, "ddof", minimum=0)

    frame = as_frame(returns).dropna()

    if len(frame) < max(2, ddof + 1):
        raise ValueError("Insufficient return observations.")

    return float(frame.iloc[:, 0].std(ddof=ddof)) * sqrt(periods_per_year)


def rolling_volatility(
    returns: TimeSeries, window: int, *, periods_per_year: int, ddof: int = 1
) -> TimeSeries:
    """Trailing volatility scaled by the requested periods per year"""
    integer(periods_per_year, "periods_per_year")
    frame = as_frame(returns)
    return restore(
        rolling_std(frame, window, ddof=ddof) * sqrt(periods_per_year), returns
    )
