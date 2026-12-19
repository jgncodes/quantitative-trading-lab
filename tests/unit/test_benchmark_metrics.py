"""Exact alignment and hand-calculated benchmark relationships."""

import pandas as pd
import pytest

from quantlab.metrics.benchmark import alpha_beta, compare_benchmark


def test_known_alpha_beta() -> None:
    market = pd.Series([-0.02, 0.01, 0.03, -0.01])
    rf = 0.01
    strategy = rf + 0.003 + 1.5 * (market - rf)
    alpha, beta = alpha_beta(strategy, market, 4, 1.01**4 - 1)
    assert alpha == pytest.approx(0.012)
    assert beta == pytest.approx(1.5)


def test_comparison() -> None:
    strategy = pd.Series([100.0, 110.0, 105.0])
    market = pd.Series([200.0, 210.0, 202.0])
    result = compare_benchmark(strategy, market, 252)
    assert result.benchmark_return == pytest.approx(0.01)
    assert result.excess_total_return == pytest.approx(0.04)
    assert result.beta is not None


def test_identical_benchmark() -> None:
    equity = pd.Series([100.0, 110.0, 90.0, 120.0])
    result = compare_benchmark(equity, equity, 252)
    assert result.alpha == pytest.approx(0.0)
    assert result.beta == pytest.approx(1.0)
    assert result.excess_total_return == 0


def test_undefined_beta() -> None:
    assert alpha_beta(pd.Series([0.1, -0.1]), pd.Series([0.0, 0.0]), 252) == (
        None,
        None,
    )
    assert alpha_beta(pd.Series([0.1]), pd.Series([0.0]), 252) == (None, None)


def test_mismatched_index() -> None:
    a = pd.Series([100.0, 110.0], index=[0, 1])
    b = pd.Series([100.0, 110.0], index=[1, 2])
    with pytest.raises(ValueError, match="indexes"):
        compare_benchmark(a, b, 252)
    with pytest.raises(ValueError, match="indexes"):
        alpha_beta(a, b, 252)


def test_insolvent_comparison() -> None:
    result = compare_benchmark(
        pd.Series([100.0, -10.0, 20.0]), pd.Series([100.0, 105.0, 110.0]), 252
    )
    assert result.alpha is None and result.beta is None
    assert result.excess_total_return == pytest.approx(-0.9)


def test_short_comparison() -> None:
    result = compare_benchmark(pd.Series([100.0]), pd.Series([200.0]), 252)
    assert result.alpha is None and result.beta is None
    assert result.excess_total_return == 0
