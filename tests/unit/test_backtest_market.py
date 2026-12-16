"""Input contracts for synchronous daily simulation"""

import numpy as np
import pandas as pd
import pytest

from quantlab.backtesting.market import MarketBars


@pytest.fixture
def prices() -> pd.DataFrame:
    return pd.DataFrame(
        {"A": [100.0, 110.0], "B": [50.0, 51.0]},
        index=pd.date_range("2025-01-02", periods=2),
    )


def test_inputs_copied(prices: pd.DataFrame) -> None:
    bars = MarketBars(prices, prices)
    prices.iloc[0, 0] = 999.0
    assert bars.opens.iloc[0, 0] == 100.0
    assert bars.closes.iloc[0, 0] == 100.0


@pytest.mark.parametrize("bad", [0, -1, np.nan, np.inf, -np.inf])
def test_bad_price(prices: pd.DataFrame, bad: float) -> None:
    opens = prices.copy()
    opens.iloc[0, 0] = bad
    with pytest.raises(ValueError):
        MarketBars(opens, prices)


@pytest.mark.parametrize(
    "kind",
    [
        "empty",
        "duplicate_symbol",
        "lowercase",
        "text",
        "bool",
        "complex",
        "unsorted",
        "duplicate_date",
        "timezone",
        "intraday",
        "nat",
        "not_datetime",
        "different_dates",
        "different_columns",
    ],
)
def test_bad_matrix(prices: pd.DataFrame, kind: str) -> None:
    frame = prices.copy()
    if kind == "empty":
        frame = frame.iloc[:0]
    elif kind == "duplicate_symbol":
        frame.columns = ["A", "A"]
    elif kind == "lowercase":
        frame.columns = ["a", "B"]
    elif kind == "text":
        frame = frame.astype(str)
    elif kind == "bool":
        frame = frame.astype(bool)
    elif kind == "complex":
        frame = frame.astype(complex)
    elif kind == "unsorted":
        frame = frame.iloc[::-1]
    elif kind == "duplicate_date":
        frame.index = pd.DatetimeIndex([prices.index[0]] * 2)
    elif kind == "timezone":
        frame = frame.tz_localize("UTC")
    elif kind == "intraday":
        frame.index = frame.index + pd.Timedelta(hours=1)
    elif kind == "nat":
        frame.index = pd.DatetimeIndex([prices.index[0], pd.NaT])
    elif kind == "not_datetime":
        frame = frame.reset_index(drop=True)
    elif kind == "different_dates":
        frame.index = frame.index + pd.Timedelta(days=1)
    elif kind == "different_columns":
        frame = frame[["B", "A"]]
    with pytest.raises(ValueError):
        MarketBars(frame, prices)


@pytest.fixture
def canonical() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "timestamp": date,
                "symbol": symbol,
                "asset_class": "equity",
                "currency": "USD",
                "open": 100.0,
                "close": 110.0,
                "adjusted_close": 80.0,
            }
            for date in pd.date_range("2025-01-02", periods=2)
            for symbol in ("A", "B")
        ]
    )


def test_canonical_adapter(canonical: pd.DataFrame) -> None:
    bars = MarketBars.from_market_data(canonical.iloc[::-1])
    assert list(bars.opens.columns) == ["A", "B"]
    assert bars.opens.iloc[0, 0] == 100.0
    assert bars.closes.iloc[0, 0] == 110.0  # NOT adjusted close
    assert bars.closes.index.is_monotonic_increasing


@pytest.mark.parametrize(
    "kind",
    [
        "missing_bar",
        "missing_open",
        "mixed_currency",
        "unknown_currency",
        "mixed_calendar",
        "inconsistent_class",
        "duplicate",
        "missing_field",
        "blank_currency",
    ],
)
def test_bad_canonical(canonical: pd.DataFrame, kind: str) -> None:
    data = canonical.copy()
    if kind == "missing_bar":
        data = data.iloc[1:]
    elif kind == "missing_open":
        data.loc[0, "open"] = np.nan
    elif kind == "mixed_currency":
        data.loc[data.symbol == "B", "currency"] = "EUR"
    elif kind == "unknown_currency":
        data.loc[0, "currency"] = None
    elif kind == "mixed_calendar":
        data.loc[data.symbol == "B", "asset_class"] = "crypto"
    elif kind == "inconsistent_class":
        data.loc[0, "asset_class"] = "etf"
    elif kind == "duplicate":
        data = pd.concat([data, data.iloc[:1]])
    elif kind == "missing_field":
        data = data.drop(columns="open")
    elif kind == "blank_currency":
        data["currency"] = " "
    with pytest.raises(ValueError):
        MarketBars.from_market_data(data)
