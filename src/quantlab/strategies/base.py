"""Minimal causal strategy interface for end-of-session decisions."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

import pandas as pd

from quantlab.backtesting.models import PortfolioSnapshot, Position


@dataclass(frozen=True, slots=True)
class StrategyContext:
    """Only observed close history and current portfolio state are supplied."""

    timestamp: pd.Timestamp
    closes: pd.DataFrame
    positions: Mapping[str, Position]
    portfolio: PortfolioSnapshot


class Strategy(Protocol):
    """Return desired signed quantities, or None to hold existing positions."""

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        """Decide at close; targets execute no earlier than the next open."""
        ...
