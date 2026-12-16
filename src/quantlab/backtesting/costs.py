"""Transparent fixed and basis-point trading cost assumptions"""

from dataclasses import dataclass
from quantlab.backtesting._validation import nonnegative

@dataclass(frozen=True, slots=True)
class TradingCosts:
    """Commission per nonzero fill and adverse slippage from reference price"""

    fixed_commission: float = 0.0
    commission_bps: float = 0.0
    slippage_bps: float = 0.0

    def __post_init__(self) -> None:
        for name in ("fixed_commission", "commission_bps", "slippage_bps"):
            object.__setattr__(self, name, 
                               nonnegative(getattr(self, name), name))
        
        if self.slippage_bps >= 10_000:
            raise ValueError("Slippage must be less than 10,000 basis points.")