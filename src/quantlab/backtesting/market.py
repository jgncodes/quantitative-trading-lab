"""Daily, synchronous open/close inputs for the first backtest engine"""

import numpy as np
import pandas as pd
from typing import Self
from dataclasses import dataclass
from quantlab.backtesting._validation import normalize_symbol

def _validate_prices(frame: pd.DataFrame) -> None:
    if frame.empty or not frame.columns.is_unique:
        raise ValueError("Expected nonempty prices with unique symbols.")
    
    if not isinstance(frame.index, pd.DatetimeIndex):
        raise ValueError("Expected a daily DatetimeIndex.")
    
    dates = frame.index
    if (
        dates.tz is not None
        or dates.hasnans
        or not dates.is_unique
        or not dates.is_monotonic_increasing
        or not dates.equals(dates.normalize())
    ):
        raise ValueError("Use unique, sorted, timezone-naive daily sessions.")
    
    for symbol in frame.columns:
        if not isinstance(symbol, str) or normalize_symbol(symbol) != symbol:
            raise ValueError("Price columns must be normalized ticker symbols.")
        
    for dtype in frame.dtypes:
        if not (pd.api.types.is_float_dtype(dtype) 
                or pd.api.types.is_integer_dtype(dtype)):
            raise ValueError("Prices must be real numeric values.")
        
    values = frame.to_numpy(dtype=float, na_value=np.nan)

    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Missing, nonfinite or nonpositive prices are banned.")


@dataclass(frozen=True, slots=True)
class MarketBars:
    """Complete synchronous daily price matrices, in a single quote currency"""

    opens: pd.DataFrame
    closes: pd.DataFrame

    def __post_init__(self) -> None:
        _validate_prices(self.opens)
        _validate_prices(self.closes)

        if not self.opens.index.equals(self.closes.index):
            raise ValueError("Open and close session labels must match.")
        
        if not self.opens.columns.equals(self.closes.columns):
            raise ValueError("Open and close symbol columns must align.")
        
        object.__setattr__(self, "opens", self.opens.copy(deep=True))
        object.__setattr__(self, "closes", self.closes.copy(deep=True))

    @classmethod
    def from_market_data(cls, data: pd.DataFrame) -> Self:
        """Adapt Step 4 canonical data; reject asynchronous/missing observations

        Only equity/ETF groups or crypto-only groups in a common explicit
        currency are supported. The caller must ensure synchronized sessions
        (e.g. US-listed equities) and complete coverage of the intended dates.
        """

        required = {
            "timestamp", "symbol", "asset_class",
            "currency", "open", "close",
        }

        if (
            data.empty
            or not data.columns.is_unique
            or not required.issubset(data.columns)
        ):
            raise ValueError("Expected canonical data with required fields.")
        
        meta = data[["symbol", "asset_class", "currency", "timestamp"]]

        if meta.isna().any().any():
            raise ValueError("Explicit instrument/session metadata required.")
        
        if (
            data["currency"].nunique() != 1
            or not data["currency"].map(
                lambda value: isinstance(value, str) and bool(value.strip())
            ).all()
        ):
            raise ValueError("All instruments must use one quote currency.")
        
        if data.groupby("symbol")["asset_class"].nunique().gt(1).any():
            raise ValueError("Inconsistent asset class for a symbol.")
        
        kinds = set(data["asset_class"])
        if not (kinds <= {"equity", "etf"} or kinds == {"crypto"}):
            raise ValueError("Use one compatible trading calendar per run.")
        
        if data.duplicated(["timestamp", "symbol"]).any():
            raise ValueError("Duplicate market observations.")
        
        opens = data.pivot(index="timestamp", columns="symbol", values="open")
        closes = data.pivot(index="timestamp", columns="symbol", values="close")

        return cls(opens.sort_index(), closes.sort_index())