"""Common numerical and chronological input contracts"""

from __future__ import annotations

from math import expm1, log1p
from typing import Any

import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_complex_dtype, is_numeric_dtype


def values(series: pd.Series[Any]) -> np.ndarray[Any, np.dtype[np.float64]]:
    """Accept a nonempty, finite, real, uniquely indexed ordered series."""
    if (
        not isinstance(series, pd.Series)
        or series.empty
        or isinstance(series.index, pd.MultiIndex)
        or series.index.hasnans
        or not series.index.is_unique
        or not series.index.is_monotonic_increasing
    ):
        raise ValueError("Expected a nonempty, uniquely indexed chronological Series.")
    if (
        not is_numeric_dtype(series.dtype)
        or is_bool_dtype(series.dtype)
        or is_complex_dtype(series.dtype)
    ):
        raise ValueError("Expected real numeric observations.")
    result = series.to_numpy(dtype=np.float64, na_value=np.nan)
    if not np.isfinite(result).all():
        raise ValueError("Missing or nonfinite observations are unsupported.")
    return result


def equity_values(series: pd.Series[Any]) -> np.ndarray[Any, np.dtype[np.float64]]:
    """Validate an equity path; later insolvency is allowed."""
    result = values(series)
    if result[0] <= 0:
        raise ValueError("Starting equity must be positive.")
    return result


def frequency(periods_per_year: int) -> int:
    """Require an explicit positive integer annualization convention."""
    if (
        isinstance(periods_per_year, bool)
        or not isinstance(periods_per_year, int)
        or periods_per_year <= 0
    ):
        raise ValueError("periods_per_year must be a positive integer.")
    return periods_per_year


def periodic_rate(annual_rate: float, periods_per_year: int) -> float:
    """Convert effective annual risk-free return to a per-period return."""
    from quantlab.backtesting._validation import finite

    rate = finite(annual_rate, "annual risk-free rate")
    if rate <= -1:
        raise ValueError("Annual risk-free rate must be greater than -1.")
    return expm1(log1p(rate) / frequency(periods_per_year))
