"""Thin, validated wrappers around established econometric tests."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any

import pandas as pd
from statsmodels.tsa.stattools import adfuller, coint

from quantlab.statistics._validation import as_frame, integer

MIN_OBSERVATIONS = 30


@dataclass(frozen=True, slots=True)
class TestResult:
    """Test statistic, approximate p-value and critical values"""

    statistic: float
    p_value: float
    critical_1pct: float
    critical_5pct: float
    critical_10pct: float
    observations: int

    def reject_null(self, alpha: float = 0.05) -> bool:
        """Return whether the p-value is strictly below alpha."""
        if not 0 < alpha < 1:
            raise ValueError("alpha must be between zero and one.")
        return self.p_value < alpha


def _series(data: pd.Series[Any]) -> pd.Series[float]:
    if not isinstance(data, pd.Series):
        raise ValueError("Econometric tests require a single Series per input")

    frame = as_frame(data)
    series = frame.iloc[:, 0]

    if len(series) < MIN_OBSERVATIONS or series.isna().any():
        raise ValueError("Econometric tests require at least 30 complete observations")

    if series.nunique() < 2:
        raise ValueError("Constant series cannot be tested")

    return series


def _validate_maxlag(maxlag: int | None) -> None:
    if maxlag is not None:
        integer(maxlag, "maxlag", minimum=0)


def _result(
    statistic: float, p_value: float, critical: tuple[float, float, float], n: int
) -> TestResult:
    if not all(isfinite(value) for value in (statistic, p_value, *critical)):
        raise ValueError("Degenerate or numerically unstable econometric test")

    if not 0 <= p_value <= 1:
        raise ValueError("Invalid test p-value.")

    return TestResult(statistic, p_value, *critical, n)


def adf_test(data: pd.Series[Any], *, maxlag: int | None = None) -> TestResult:
    """ADF test with intercept and AIC lag selection, null is a unit root"""
    series = _series(data)
    _validate_maxlag(maxlag)

    result = adfuller(series.to_numpy(), maxlag=maxlag, regression="c", autolag="AIC")
    critical = result[4]

    return _result(
        float(result[0]),
        float(result[1]),
        (float(critical["1%"]), float(critical["5%"]), float(critical["10%"])),
        len(series),
    )


def cointegration_test(
    y: pd.Series[Any], x: pd.Series[Any], *, maxlag: int | None = None
) -> TestResult:
    """Engle-Granger test with intercept; inputs must be aligned I(1) levels"""
    left, right = _series(y), _series(x)

    if not left.index.equals(right.index):
        raise ValueError("Cointegration requires identical, explicitly aligned indexes")

    _validate_maxlag(maxlag)

    result = coint(
        left.to_numpy(), right.to_numpy(), trend="c", maxlag=maxlag, autolag="aic"
    )
    critical = result[2]

    return _result(
        float(result[0]),
        float(result[1]),
        (float(critical[0]), float(critical[1]), float(critical[2])),
        len(left),
    )
