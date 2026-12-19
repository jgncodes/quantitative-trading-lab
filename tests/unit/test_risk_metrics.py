"""Deterministic drawdowns and empirical loss-tail conventions"""

import pandas as pd
import pytest

from quantlab.metrics.risk import (
    calmar_ratio,
    conditional_value_at_risk,
    drawdown_series,
    maximum_drawdown,
    value_at_risk,
)


def test_drawdown() -> None:
    equity = pd.Series([100.0, 120.0, 90.0, 110.0, 130.0])
    expected = pd.Series([0.0, 0.0, -0.25, 110 / 120 - 1, 0.0], name="drawdown")
    pd.testing.assert_series_equal(drawdown_series(equity), expected)
    assert maximum_drawdown(equity) == 0.25
    assert calmar_ratio(equity, 4) == pytest.approx(0.3 / 0.25)


def test_no_drawdown() -> None:
    equity = pd.Series([100.0, 100.0, 110.0])
    assert maximum_drawdown(equity) == 0
    assert calmar_ratio(equity, 252) is None


def test_insolvency_drawdown() -> None:
    equity = pd.Series([100.0, -20.0])
    assert maximum_drawdown(equity) == pytest.approx(1.2)
    assert calmar_ratio(equity, 252) is None


def test_empirical_tail() -> None:
    r = pd.Series([-0.10, -0.05, -0.02, 0.0, 0.03])
    assert value_at_risk(r, 0.7) == pytest.approx(0.05)
    assert conditional_value_at_risk(r, 0.7) == pytest.approx((0.1 + 0.5 * 0.05) / 1.5)
    assert conditional_value_at_risk(r, 0.8) == pytest.approx(0.1)


def test_tail_ties() -> None:
    r = pd.Series([-0.1, -0.05, -0.05, 0.1])
    assert conditional_value_at_risk(r, 0.625) == pytest.approx(
        (0.1 + 0.5 * 0.05) / 1.5
    )


def test_all_gains() -> None:
    r = pd.Series([0.01, 0.03, 0.02])
    assert value_at_risk(r) == pytest.approx(-0.01)
    assert conditional_value_at_risk(r) == pytest.approx(-0.01)


@pytest.mark.parametrize("confidence", [0.0, 1.0, -1.0, 1.1, float("nan"), True])
def test_invalid_confidence(confidence: float) -> None:
    with pytest.raises(ValueError):
        value_at_risk(pd.Series([0.1, -0.1]), confidence)
    with pytest.raises(ValueError):
        conditional_value_at_risk(pd.Series([0.1, -0.1]), confidence)


def test_insufficient_returns() -> None:
    r = pd.Series([-0.1])
    assert value_at_risk(r) is None
    assert conditional_value_at_risk(r) is None
