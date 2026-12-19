"""Journal-derived fill statistics, gross closure P&L and costs"""

from dataclasses import dataclass
from math import fsum

from quantlab.backtesting.results import BacktestResult


@dataclass(frozen=True, slots=True)
class TradingMetrics:
    """Counts and costs for a backtest; win statistics are per closing fill."""

    fills: int
    closing_fills: int
    winning_closures: int
    losing_closures: int
    breakeven_closures: int
    win_rate: float | None
    profit_factor: float | None
    gross_profit: float
    gross_loss: float
    realized_pnl: float
    unrealized_pnl: float
    commissions: float
    slippage: float
    total_execution_cost: float
    traded_notional: float
    cumulative_turnover: float | None
    rejected_batches: int
    expired_batches: int


def trade_metrics(result: BacktestResult) -> TradingMetrics:
    """Summarize accepted fills, not signals or full round trips.

    Replay quantities from the journal to detect partial closures and reversals
    including zero-P&L closures. Gross P&L uses execution prices (slippage
    already included), excludes commissions, and excludes open-position P&L.
    """
    if not result.history:
        raise ValueError("Backtest must contain valuation history.")
    quantities: dict[str, float] = {}
    closures: list[float] = []
    fills = 0
    for batch in result.batches:
        for trade in batch.trades:
            fills += 1
            symbol = trade.fill.symbol
            old = quantities.get(symbol, 0.0)
            if old != 0 and (old > 0) != (trade.fill.quantity > 0):
                closures.append(trade.realized_pnl)
            quantities[symbol] = trade.quantity_after
    wins = [p for p in closures if p > 0]
    losses = [p for p in closures if p < 0]
    gross_profit = fsum(wins)
    gross_loss = -fsum(losses) if losses else 0.0
    commissions = fsum(record.commissions for record in result.history)
    slippage = fsum(record.slippage for record in result.history)
    turnover_values = [record.turnover for record in result.history]
    turnover = (
        None
        if any(value is None for value in turnover_values)
        else fsum(value for value in turnover_values if value is not None)
    )
    final = result.history[-1].snapshot
    return TradingMetrics(
        fills=fills,
        closing_fills=len(closures),
        winning_closures=len(wins),
        losing_closures=len(losses),
        breakeven_closures=len(closures) - len(wins) - len(losses),
        win_rate=len(wins) / len(closures) if closures else None,
        profit_factor=gross_profit / gross_loss if gross_loss else None,
        gross_profit=gross_profit,
        gross_loss=gross_loss,
        realized_pnl=final.realized_pnl,
        unrealized_pnl=final.unrealized_pnl,
        commissions=commissions,
        slippage=slippage,
        total_execution_cost=commissions + slippage,
        traded_notional=fsum(record.traded_notional for record in result.history),
        cumulative_turnover=turnover,
        rejected_batches=sum(batch.status == "rejected" for batch in result.batches),
        expired_batches=sum(batch.status == "expired" for batch in result.batches),
    )
