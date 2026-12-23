"""Tabular views of the executed journal; no strategy or accounting logic."""

from __future__ import annotations

import pandas as pd

from quantlab.backtesting.results import BacktestResult

TRADE_COLUMNS = (
    "fill_id",
    "batch_id",
    "signal_at",
    "execution_at",
    "symbol",
    "side",
    "quantity",
    "price",
    "fee",
    "realized_pnl",
    "cash_after",
    "quantity_after",
)


def trades_frame(result: BacktestResult) -> pd.DataFrame:
    """One row per accepted fill, in journal order, even for partial closes."""
    rows: list[dict[str, object]] = []
    for batch_id, batch in enumerate(result.batches, start=1):
        for trade in batch.trades:
            if batch.status != "filled" or batch.execution_at is None:
                raise ValueError(
                    "An accepted fill must belong to an executed, filled batch."
                )
            fill = trade.fill
            rows.append(
                {
                    "fill_id": len(rows) + 1,
                    "batch_id": batch_id,
                    "signal_at": batch.signal_at,
                    "execution_at": batch.execution_at,
                    "symbol": fill.symbol,
                    "side": "BUY" if fill.quantity > 0 else "SELL",
                    "quantity": fill.quantity,
                    "price": fill.price,
                    "fee": fill.fee,
                    "realized_pnl": trade.realized_pnl,
                    "cash_after": trade.cash_after,
                    "quantity_after": trade.quantity_after,
                }
            )
    return pd.DataFrame(rows, columns=list(TRADE_COLUMNS))


def positions_frame(result: BacktestResult) -> pd.DataFrame:
    """Reconstruct close quantities for traded symbols using accepted fills.

    Use quantity_after from the ledger, not target orders. Carry holdings
    across sessions without fills; zero is flat, negative is short.
    """
    dates = pd.DatetimeIndex(
        [record.timestamp for record in result.history], name="timestamp"
    )
    if (
        dates.empty
        or dates.hasnans
        or not dates.is_unique
        or not dates.is_monotonic_increasing
    ):
        raise ValueError("Expected nonempty, unique, chronological valuation dates.")

    trades = trades_frame(result)
    symbols = sorted(str(symbol) for symbol in trades["symbol"].unique())
    positions = pd.DataFrame(index=dates, columns=symbols, dtype=float)
    for batch in result.batches:
        if not batch.trades:
            continue
        if batch.execution_at is None or batch.execution_at not in dates:
            raise ValueError("Fill execution date must be a recorded valuation date.")
        for trade in batch.trades:
            positions.loc[batch.execution_at, trade.fill.symbol] = trade.quantity_after
    return positions.ffill().fillna(0.0)
