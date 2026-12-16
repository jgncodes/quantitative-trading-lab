"""Convert absolute target quantities to fills at observed reference prices"""

from dataclasses import dataclass
from collections.abc import Mapping
from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.models import Fill, Position
from quantlab.backtesting._validation import finite, positive

@dataclass(frozen=True, slots=True)
class Order:
    """Signed change in position quantity"""

    symbol: str
    quantity: float


def validate_targets(
    targets: Mapping[str, float], symbols: set[str]
) -> dict[str, float]:
    """Require known symbols and finite quantities; omitted means flat."""
    if not isinstance(targets, Mapping):
        raise ValueError("Strategy must return a mapping of targets or None.")
    
    result: dict[str, float] = {}

    for symbol, quantity in targets.items():
        if symbol not in symbols:
            raise ValueError(f"Unknown target symbol: {symbol}.")
        
        result[symbol] = finite(quantity, f"target for {symbol}")

    return result


def generate_orders(
    targets: Mapping[str, float], positions: Mapping[str, Position]
) -> tuple[Order, ...]:
    """A target mapping replaces the entire portfolio; {} means flatten"""
    orders: list[Order] = []

    for symbol in sorted(set(targets) | set(positions)):
        position = positions.get(symbol)
        current = position.quantity if position is not None else 0.0
        delta = finite(targets.get(symbol, 0.0) - current, "order quantity")

        if delta != 0:
            orders.append(Order(symbol, delta))

    return tuple(orders)


def simulate_fill(
    order: Order, reference_price: float, costs: TradingCosts
) -> Fill:
    """Buys pay more; sells receive less. Commission uses executed notional"""
    reference = positive(reference_price, "reference price")
    direction = 1 if order.quantity > 0 else -1
    price = reference * (1 + direction * costs.slippage_bps / 10_000)

    fee = costs.fixed_commission + abs(order.quantity * price) * (
        costs.commission_bps / 10_000
    )

    return Fill(order.symbol, order.quantity, price, fee)