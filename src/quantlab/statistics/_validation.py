"""input contracts for ordered time series"""

from __future__ import annotations

from typing import Any, TypeVar

import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_complex_dtype, is_numeric_dtype

TimeSeries = TypeVar("TimeSeries", "pd.Series[Any]", pd.DataFrame)


def as_frame(
    data: pd.Series[Any] | pd.DataFrame, *, positive: bool = False
) -> pd.DataFrame:
    """Validate ordered observations, preserving NaN and rejecting infinity"""
    if not isinstance(data, (pd.Series, pd.DataFrame)):
        raise ValueError("Expected a pandas Series or DataFrame.")

    frame = data.to_frame() if isinstance(data, pd.Series) else data

    if (
        frame.empty
        or isinstance(frame.index, pd.MultiIndex)
        or frame.index.hasnans
        or not frame.index.is_unique
        or not frame.index.is_monotonic_increasing
    ):
        raise ValueError("Expected nonempty, uniquely indexed, chronological data.")

    if not frame.columns.is_unique:
        raise ValueError("Column labels must be unique.")

    if any(
        not is_numeric_dtype(dtype) or is_bool_dtype(dtype) or is_complex_dtype(dtype)
        for dtype in frame.dtypes
    ):
        raise ValueError("Expected real numeric data.")

    values = frame.to_numpy(dtype=np.float64, na_value=np.nan)

    if np.isinf(values).any():
        raise ValueError("Infinite observations are not supported.")

    if positive and np.any(values[~np.isnan(values)] <= 0):
        raise ValueError("Observed prices must be strictly positive.")

    return pd.DataFrame(values, index=frame.index, columns=frame.columns)


def restore[TimeSeries: ("pd.Series[Any]", pd.DataFrame)](
    frame: pd.DataFrame, original: TimeSeries
) -> TimeSeries:
    """Return the same container shape and preserve a Series name"""
    if isinstance(original, pd.Series):
        result = frame.iloc[:, 0]
        result.name = original.name
        return result

    return frame


def integer(value: int, name: str, *, minimum: int = 1) -> None:
    """Reject non-integer, boolean and out-of-range parameters"""
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}.")
