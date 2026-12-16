"""Verify orders and adverse execution cost calculations"""

import pytest

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.execution import (
    Order,
    generate_orders,
    simulate_fill,
    validate_targets,
)
from quantlab.backtesting.models import Position


@pytest.mark.parametrize(
    "kwargs",
    [
        {"fixed_commission": -1},
        {"commission_bps": -1},
        {"slippage_bps": -1},
        {"slippage_bps": 10_000},
        {"slippage_bps": float("nan")},
        {"fixed_commission": float("inf")},
        {"commission_bps": True},
    ],
)
def test_invalid_costs(kwargs: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        TradingCosts(**kwargs)


@pytest.mark.parametrize(
    ("quantity", "price", "fee"), [(10, 101, 3.01), (-10, 99, 2.99)]
)
def test_fill(quantity: float, price: float, fee: float) -> None:
    fill = simulate_fill(Order("A", quantity), 100, TradingCosts(2, 10, 100))
    assert fill.price == pytest.approx(price)
    assert fill.fee == pytest.approx(fee)
    assert fill.quantity == quantity


def test_order_generation() -> None:
    positions = {
        "A": Position("A", 10, 100),
        "B": Position("B", -5, 100),
        "C": Position("C", 2, 100),
    }
    assert generate_orders({"A": -5, "B": -5, "D": 3}, positions) == (
        Order("A", -15),
        Order("C", -2),
        Order("D", 3),
    )
    assert generate_orders({"A": 10}, {"A": positions["A"]}) == ()
    assert generate_orders({}, positions) == (
        Order("A", -10),
        Order("B", 5),
        Order("C", -2),
    )


@pytest.mark.parametrize(
    "targets", [{"NO": 1}, {"A": float("inf")}, {"A": float("nan")}, {"A": True}, [1]]
)
def test_bad_targets(targets: object) -> None:
    with pytest.raises(ValueError):
        validate_targets(targets, {"A"})


def test_valid_targets() -> None:
    assert validate_targets({"A": -1, "B": 0}, {"A", "B"}) == {"A": -1.0, "B": 0.0}
