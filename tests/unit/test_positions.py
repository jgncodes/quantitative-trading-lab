"""Deterministic tests for fills and average-cost position transitions"""

from dataclasses import FrozenInstanceError

import pytest

from quantlab.backtesting.models import Fill, Position
from quantlab.backtesting.positions import apply_fill


@pytest.mark.parametrize(
    ("initial", "quantity", "price", "remaining", "average", "realized"),
    [
        (None, 10, 100, 10, 100, 0),
        (None, -10, 100, -10, 100, 0),
        (10, 20, 115, 30, 110, 0),
        (-10, -20, 115, -30, 110, 0),
        (10, -4, 120, 6, 100, 80),
        (-10, 4, 80, -6, 100, 80),
        (10, -4, 80, 6, 100, -80),
        (-10, 4, 120, -6, 100, -80),
        (10, -10, 120, 0, None, 200),
        (-10, 10, 80, 0, None, 200),
        (10, -15, 120, -5, 120, 200),
        (-10, 15, 80, 5, 80, 200),
    ],
)
def test_position_transitions(initial, quantity, price, remaining, average, realized):
    old = Position("A", initial, 100) if initial is not None else None
    new, pnl = apply_fill(old, Fill("A", quantity, price, fee=2))
    assert pnl == pytest.approx(realized)
    if remaining == 0:
        assert new is None
    else:
        assert new is not None
        assert new.quantity == pytest.approx(remaining)
        assert new.average_entry_price == pytest.approx(average)
    if old is not None:
        assert old.quantity == initial
        assert old.average_entry_price == 100


@pytest.mark.parametrize("quantity", [0, float("nan"), float("inf"), True, "2"])
def test_invalid_fill_quantity(quantity):
    with pytest.raises(ValueError):
        Fill("A", quantity, 10)


@pytest.mark.parametrize("price", [0, -1, float("inf"), float("nan"), False])
def test_invalid_fill_price(price):
    with pytest.raises(ValueError):
        Fill("A", 1, price)


@pytest.mark.parametrize("fee", [-1, float("nan"), float("inf"), True])
def test_invalid_fee(fee):
    with pytest.raises(ValueError):
        Fill("A", 1, 10, fee)


@pytest.mark.parametrize("symbol", ["", " ", "A B", "A,B", None])
def test_invalid_symbol(symbol):
    with pytest.raises(ValueError):
        Fill(symbol, 1, 10)


def test_immutable_normalized_fill():
    fill = Fill(" aapl ", 0.25, 100)
    assert fill.symbol == "AAPL"
    with pytest.raises(FrozenInstanceError):
        fill.quantity = 3


def test_position_validation():
    with pytest.raises(ValueError):
        Position("A", 0, 100)
    with pytest.raises(ValueError):
        Position("A", 1, -100)
    with pytest.raises(ValueError, match="symbols"):
        apply_fill(Position("A", 1, 10), Fill("B", 1, 10))


def test_short_mark_values():
    position = Position("A", -3, 100)
    assert position.market_value(80) == -240
    assert position.unrealized_pnl(80) == 60
    with pytest.raises(ValueError):
        position.market_value(float("nan"))


def test_overflow_notional_rejected():
    with pytest.raises(ValueError, match="notional"):
        Fill("A", 1e200, 1e200)
