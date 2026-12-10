"""Pure average-cost position transitions, independent of portfolio cash"""

from quantlab.backtesting._validation import finite
from quantlab.backtesting.models import Fill, Position


def apply_fill(position: Position | None, fill: Fill) -> tuple[Position | None, float]:
    """Return the new position and realized gross P&L without mutating inputs."""
    if position is None:
        return Position(fill.symbol, fill.quantity, fill.price), 0.0
    
    if position.symbol != fill.symbol:
        raise ValueError("Fill and position symbols must match.")

    old = position.quantity
    delta = fill.quantity
    new = finite(old + delta, "position quantity")
    same_side = (old > 0) == (delta > 0)

    if same_side:
        # Normalize weights before multiplying to avoid unnecessary overflow.
        old_weight = abs(old) / abs(new)
        delta_weight = abs(delta) / abs(new)
        average = (
            old_weight * position.average_entry_price + delta_weight * fill.price
        )
        return Position(fill.symbol, new, average), 0.0

    closed_quantity = min(abs(old), abs(delta))
    direction = 1.0 if old > 0 else -1.0
    realized = finite(
        closed_quantity * direction * (fill.price - position.average_entry_price),
        "realized P&L",
    )
    if new == 0:
        return None, realized

    # A reversal opens the residual quantity at this fill's price.
    average = position.average_entry_price if (new > 0) == (old > 0) else fill.price
    return Position(fill.symbol, new, average), realized