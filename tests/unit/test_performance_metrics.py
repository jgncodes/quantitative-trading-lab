"""Hand-calculated performance metrics and undefined cases"""

import pytest
import numpy as np
import pandas as pd

from quantlab.metrics.performance import (
    annualized_return,
    annualized_volatility,
    cumulative_return,
    periodic_returns,
    sharpe_ratio,
    sortino_ratio,
)


def test_returns() -> None:
    equity = pd.Series([100., 110., 99.], index=pd.date_range("2025-01-01", periods=3))
    expected = pd.Series([.1, -.1], index=equity.index[1:], name="return")
    pd.testing.assert_series_equal(periodic_returns(equity), expected)
    assert cumulative_return(equity) == pytest.approx(-.01)
    assert annualized_return(equity, 4) == pytest.approx(.99**2 - 1)


def test_metrics_hand_calculated() -> None:
    r = pd.Series([.02, -.01, .03, -.02])
    std = np.sqrt(.0017 / 3)
    assert annualized_volatility(r, 4) == pytest.approx(std * 2)
    assert sharpe_ratio(r, 4) == pytest.approx(.005 / std * 2)
    assert sortino_ratio(r, 4) == pytest.approx(.005 / np.sqrt(.0005 / 4) * 2)


def test_effective_risk_free_rate() -> None:
    r = pd.Series([.02, .04])
    rf = 1.01**4 - 1
    assert sharpe_ratio(r, 4, rf) == pytest.approx(.02 / np.sqrt(.0002) * 2)


@pytest.mark.parametrize("n", [0, -1, True, 2.5])
def test_invalid_frequency(n: int) -> None:
    with pytest.raises(ValueError):
        annualized_return(pd.Series([100, 110]), n)


@pytest.mark.parametrize("rf", [-1., -2., np.inf, np.nan, True])
def test_invalid_rate(rf: float) -> None:
    with pytest.raises(ValueError):
        sharpe_ratio(pd.Series([.1, -.1]), 252, rf)


@pytest.mark.parametrize("series", [
    pd.Series([], dtype=float), pd.Series([100., np.nan]),
    pd.Series([100., np.inf]), pd.Series(["100", "110"]),
    pd.Series([True, False]), pd.Series([1+2j, 2+3j]),
    pd.Series([100, 110], index=[1, 0]), pd.Series([100, 110], index=[0, 0]),
    pd.Series([0, 100]), pd.Series([-100, 100]),
    pd.Series([100, 110], index=[0, np.nan]),
])
def test_invalid_equity(series: pd.Series) -> None:
    with pytest.raises(ValueError):
        cumulative_return(series)


def test_undefined_ratios() -> None:
    assert sharpe_ratio(pd.Series([.1, .1]), 252) is None
    assert sortino_ratio(pd.Series([.1, .2]), 252) is None
    assert annualized_volatility(pd.Series([.1]), 252) is None
    assert sharpe_ratio(pd.Series([.1]), 252) is None
    assert sortino_ratio(pd.Series([-.1]), 252) is None
    assert annualized_return(pd.Series([100]), 252) is None
    assert periodic_returns(pd.Series([100])).empty
    assert annualized_volatility(pd.Series([0., 0.]), 252) == 0


@pytest.mark.parametrize("terminal", [0., -20.])
def test_insolvency(terminal: float) -> None:
    equity = pd.Series([100., terminal, 50.])
    assert cumulative_return(equity) == -.5
    assert annualized_return(equity, 252) is None
    with pytest.raises(ValueError):
        periodic_returns(equity)