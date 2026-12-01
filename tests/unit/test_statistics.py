"""Deterministic tests of reusable statistics"""

import numpy as np
import pandas as pd
import pytest
from statsmodels.tsa.stattools import adfuller, coint

from quantlab.statistics import (
    adf_test,
    annualized_volatility,
    cointegration_test,
    correlation_matrix,
    covariance_matrix,
    log_returns,
    rolling_mean,
    rolling_std,
    rolling_volatility,
    simple_returns,
    z_score,
)


@pytest.fixture
def prices() -> pd.Series:
    return pd.Series([100.0, 110.0, 99.0], name="AAPL")


def test_simple_returns(prices: pd.Series) -> None:
    expected = pd.Series([np.nan, 0.1, -0.1], name="AAPL")
    pd.testing.assert_series_equal(simple_returns(prices), expected)


def test_log_returns(prices: pd.Series) -> None:
    result = log_returns(prices)
    np.testing.assert_allclose(result.iloc[1:], np.log([1.1, 0.9]))
    assert result.iloc[1:].sum() == pytest.approx(np.log(0.99))
    assert pd.isna(result.iloc[0])


@pytest.mark.parametrize("function", [simple_returns, log_returns])
def test_missing_prices_not_filled(function) -> None:
    result = function(pd.Series([100.0, np.nan, 110.0, 121.0]))
    assert result.iloc[:3].isna().all()
    assert np.isfinite(result.iloc[3])


@pytest.mark.parametrize("function", [simple_returns, log_returns])
@pytest.mark.parametrize("bad", [0.0, -1.0, np.inf, -np.inf])
def test_invalid_prices(function, bad: float) -> None:
    with pytest.raises(ValueError):
        function(pd.Series([100.0, bad]))


def test_return_dataframe(prices: pd.Series) -> None:
    frame = pd.DataFrame({"A": prices, "B": prices * 2})
    result = simple_returns(frame)
    assert list(result.columns) == ["A", "B"]
    np.testing.assert_allclose(result["A"], result["B"], equal_nan=True)


@pytest.mark.parametrize("index", [[1, 0], [0, 0]])
def test_invalid_time_index(index: list[int]) -> None:
    with pytest.raises(ValueError):
        simple_returns(pd.Series([100.0, 110.0], index=index))


@pytest.mark.parametrize(
    "data", [pd.Series(dtype=float), pd.Series(["1", "2"]), pd.Series([True, False])]
)
def test_invalid_input(data: pd.Series) -> None:
    with pytest.raises(ValueError):
        rolling_mean(data, 2)


def test_rolling_mean_and_std() -> None:
    data = pd.Series([1.0, 2.0, 3.0, 4.0])
    np.testing.assert_allclose(rolling_mean(data, 3), [np.nan, np.nan, 2, 3])
    np.testing.assert_allclose(rolling_std(data, 3), [np.nan, np.nan, 1, 1])
    assert rolling_std(data, 3, ddof=0).iloc[-1] == pytest.approx(np.sqrt(2 / 3))


def test_z_score() -> None:
    data = pd.Series([1.0, 2.0, 3.0, 4.0])
    np.testing.assert_allclose(z_score(data, 3), [np.nan, np.nan, 1, 1])
    np.testing.assert_allclose(z_score(data, 3, lag=1), [np.nan, np.nan, np.nan, 2])


def test_constant_z_score() -> None:
    assert z_score(pd.Series([3.0] * 5), 3).isna().all()


def test_incomplete_window() -> None:
    series = pd.Series([1.0, np.nan, 3.0, 4.0, 5.0])
    assert rolling_mean(series, 3).iloc[:4].isna().all()
    assert rolling_mean(series, 3).iloc[4] == 4.0
    assert rolling_mean(series, 10).isna().all()


@pytest.mark.parametrize("window", [0, -1, True, 2.5])
def test_invalid_window(window) -> None:
    with pytest.raises(ValueError):
        rolling_mean(pd.Series([1.0, 2.0]), window)


def test_invalid_ddof_and_lag() -> None:
    data = pd.Series([1.0, 2.0, 3.0])
    with pytest.raises(ValueError):
        rolling_std(data, 2, ddof=2)
    with pytest.raises(ValueError):
        z_score(data, 2, lag=-1)


@pytest.mark.parametrize("function", [rolling_mean, rolling_std, z_score])
def test_rolling_prefix_invariance(function) -> None:
    data = pd.Series([1.0, 2.0, 3.0, 4.0, 1000.0])
    pd.testing.assert_series_equal(
        function(data, 3).iloc[:4], function(data.iloc[:4], 3)
    )


def test_correlation_covariance() -> None:
    data = pd.DataFrame(
        {"A": [1.0, 2.0, 3.0], "B": [2.0, 4.0, 6.0], "C": [3.0, 2.0, 1.0]}
    )
    np.testing.assert_allclose(
        correlation_matrix(data), [[1, 1, -1], [1, 1, -1], [-1, -1, 1]]
    )
    np.testing.assert_allclose(
        covariance_matrix(data), [[1, 2, -1], [2, 4, -2], [-1, -2, 1]]
    )
    np.testing.assert_allclose(
        covariance_matrix(data, ddof=0), covariance_matrix(data) * 2 / 3
    )


def test_common_sample() -> None:
    data = pd.DataFrame({"A": [1.0, 2.0, 3.0, 4.0], "B": [2.0, np.nan, 4.0, 8.0]})
    pd.testing.assert_frame_equal(covariance_matrix(data), data.dropna().cov())
    pd.testing.assert_frame_equal(correlation_matrix(data), data.dropna().corr())
    with pytest.raises(ValueError):
        correlation_matrix(data, min_observations=4)


def test_constant_correlation() -> None:
    frame = pd.DataFrame({"A": [1.0, 2.0, 3.0], "B": [2.0, 2.0, 2.0]})
    assert correlation_matrix(frame)["B"].isna().all()
    assert covariance_matrix(frame)["B"].eq(0).all()


def test_volatility() -> None:
    returns = pd.Series([-0.01, 0.0, 0.01, np.nan])
    assert annualized_volatility(returns, periods_per_year=252) == pytest.approx(
        0.01 * np.sqrt(252)
    )
    assert annualized_volatility(returns, periods_per_year=365) == pytest.approx(
        0.01 * np.sqrt(365)
    )
    result = rolling_volatility(returns, 3, periods_per_year=252)
    assert result.iloc[2] == pytest.approx(0.01 * np.sqrt(252))
    assert pd.isna(result.iloc[3])


def test_invalid_volatility() -> None:
    with pytest.raises(ValueError):
        annualized_volatility(pd.Series([0.1]), periods_per_year=252)
    with pytest.raises(ValueError):
        annualized_volatility(pd.Series([0.1, 0.2]), periods_per_year=0)


@pytest.fixture
def synthetic_series() -> tuple[pd.Series, pd.Series, pd.Series]:
    rng = np.random.default_rng(42)
    x = pd.Series(100 + rng.normal(size=400).cumsum())
    noise = pd.Series(rng.normal(scale=0.5, size=400))
    y = 5 + 2 * x + noise
    return x, y, noise


def test_adf_reference(synthetic_series) -> None:
    _, _, noise = synthetic_series
    expected = adfuller(noise.to_numpy(), regression="c", autolag="AIC")
    result = adf_test(noise)
    assert result.statistic == pytest.approx(expected[0])
    assert result.p_value == pytest.approx(expected[1])
    assert result.critical_5pct == pytest.approx(expected[4]["5%"])
    assert result.reject_null()
    assert result.observations == len(noise)
    with pytest.raises(ValueError):
        result.reject_null(1)


def test_cointegration_reference(synthetic_series) -> None:
    x, y, _ = synthetic_series
    expected = coint(y.to_numpy(), x.to_numpy(), trend="c", autolag="aic")
    result = cointegration_test(y, x)
    assert result.statistic == pytest.approx(expected[0])
    assert result.p_value == pytest.approx(expected[1])
    assert result.critical_5pct == pytest.approx(expected[2][1])
    assert result.reject_null()


@pytest.mark.parametrize(
    "data", [pd.Series([1.0] * 40), pd.Series(range(10)), pd.Series([1.0, np.nan] * 20)]
)
def test_invalid_econometric_series(data: pd.Series) -> None:
    with pytest.raises(ValueError):
        adf_test(data)


def test_misaligned_cointegration(synthetic_series) -> None:
    x, y, _ = synthetic_series
    with pytest.raises(ValueError, match="aligned"):
        cointegration_test(y, x.rename(index=lambda i: i + 1))


def test_collinear_cointegration(synthetic_series) -> None:
    from statsmodels.tools.sm_exceptions import CollinearityWarning

    x, _, _ = synthetic_series
    with (
        pytest.warns(CollinearityWarning),
        pytest.raises(ValueError, match="Degenerate"),
    ):
        cointegration_test(2 * x + 5, x)
