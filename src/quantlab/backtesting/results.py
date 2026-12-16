"""Dated simulation records"""

import pandas as pd
from typing import Literal
from dataclasses import asdict, dataclass
from quantlab.backtesting.execution import Order
from quantlab.backtesting.models import PortfolioSnapshot, Trade

@dataclass(frozen=True, slots=True)
class OrderBatch:
    """Outcome of one strategy decision; rejected batches never mutate ledger"""

    signal_at: pd.Timestamp
    execution_at: pd.Timestamp | None
    targets: tuple[tuple[str, float], ...]
    orders: tuple[Order, ...]
    trades: tuple[Trade, ...]
    status: Literal["filled", "rejected", "noop", "expired"]
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class EquityRecord:
    """Close valuation with that session's executed costs and turnover"""

    timestamp: pd.Timestamp
    snapshot: PortfolioSnapshot
    traded_notional: float
    turnover: float | None
    commissions: float
    slippage: float


@dataclass(frozen=True, slots=True)
class BacktestResult:
    """Immutable journal and valuation history for downstream evaluation"""

    initial_cash: float
    history: tuple[EquityRecord, ...]
    batches: tuple[OrderBatch, ...]

    def equity_frame(self) -> pd.DataFrame:
        """Export close valuations and per-session execution statistics"""
        
        rows = [
            {
                "timestamp": record.timestamp,
                **asdict(record.snapshot),
                "traded_notional": record.traded_notional,
                "turnover": record.turnover,
                "commissions": record.commissions,
                "slippage": record.slippage,
            }
            for record in self.history
        ]

        return pd.DataFrame(rows).set_index("timestamp")