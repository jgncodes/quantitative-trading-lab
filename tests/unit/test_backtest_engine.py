"""Deterministic tests using the original Step 6 ledger."""

from collections.abc import Mapping

import pandas as pd
import pytest

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.strategies.base import StrategyContext


class Scheduled:
    def __init__(self, decisions: Mapping[int, Mapping[str, float]]) -> None:
        self.decisions = decisions

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        return self.decisions.get(len(context.closes) - 1)


@pytest.fixture
def bars() -> MarketBars:
    dates = pd.date_range("2025-01-02", periods=4, freq="B")
    opens = pd.DataFrame(
        {"A": [90.0, 100.0, 110.0, 120.0], "B": [110.0, 100.0, 95.0, 90.0]}, index=dates
    )
    closes = pd.DataFrame(
        {"A": [95.0, 105.0, 115.0, 125.0], "B": [105.0, 98.0, 93.0, 85.0]}, index=dates
    )
    return MarketBars(opens, closes)


def test_buy_and_hold(bars: MarketBars) -> None:
    result = BacktestEngine().run(bars, Scheduled({0: {"A": 10}}))
    assert [r.snapshot.equity for r in result.history] == [10000, 10050, 10150, 10250]
    batch = result.batches[0]
    assert batch.signal_at == bars.closes.index[0]
    assert batch.execution_at == bars.closes.index[1]
    assert batch.trades[0].fill.price == 100
    assert batch.status == "filled"
    assert result.history[1].turnover == pytest.approx(0.1)
    assert result.history[-1].snapshot.unrealized_pnl == 250
    assert result.equity_frame().index.equals(bars.closes.index)


def test_pair_round_trip(bars: MarketBars) -> None:
    result = BacktestEngine(costs=TradingCosts(fixed_commission=2)).run(
        bars, Scheduled({0: {"A": 25, "B": -25}, 1: {}})
    )
    assert [r.snapshot.equity for r in result.history] == [10000, 10171, 10367, 10367]
    end = result.history[-1].snapshot
    assert end.realized_pnl == 375
    assert end.unrealized_pnl == 0
    assert end.total_fees == 8
    assert end.gross_exposure == 0
    assert len(result.batches[0].trades) == 2
    assert len(result.batches[1].trades) == 2
    for row in result.history:
        state = row.snapshot
        assert state.equity == pytest.approx(
            result.initial_cash
            + state.realized_pnl
            + state.unrealized_pnl
            - state.total_fees
        )


def test_slippage_and_commission_not_double_counted(bars: MarketBars) -> None:
    result = BacktestEngine(costs=TradingCosts(2, 10, 100)).run(
        bars, Scheduled({0: {"A": 10, "B": -10}})
    )
    row = result.history[1]
    assert row.commissions == pytest.approx(6)
    assert row.slippage == pytest.approx(20)
    assert row.traded_notional == pytest.approx(2000)
    assert row.snapshot.equity == pytest.approx(
        10044
    )  # +70 market P&L -20 slippage -6 fees
    assert row.snapshot.total_fees == pytest.approx(6)


def test_rejected_batch_atomic(bars: MarketBars) -> None:
    result = BacktestEngine(initial_cash=1000).run(
        bars, Scheduled({0: {"A": 20, "B": -20}, 1: {"A": 1}})
    )
    first, second = result.batches
    assert first.status == "rejected" and first.reason and not first.trades
    assert result.history[1].snapshot.equity == 1000
    assert result.history[1].traded_notional == 0
    assert result.history[1].commissions == 0
    assert second.status == "filled"


def test_hold_noop_and_expiration(bars: MarketBars) -> None:
    result = BacktestEngine().run(bars, Scheduled({0: {"A": 10}, 1: {"A": 10}, 3: {}}))
    assert [b.status for b in result.batches] == ["filled", "noop", "expired"]
    assert result.batches[-1].execution_at is None
    assert result.history[-1].snapshot.gross_exposure == 1250


def test_signal_on_last_day_never_executes(bars: MarketBars) -> None:
    result = BacktestEngine().run(bars, Scheduled({3: {"A": 10}}))
    assert result.batches[0].status == "expired"
    assert result.history[-1].snapshot.equity == 10000


def test_position_reversal(bars: MarketBars) -> None:
    result = BacktestEngine().run(bars, Scheduled({0: {"A": 10}, 1: {"A": -5}}))
    trade = result.batches[1].trades[0]
    assert trade.fill.quantity == -15
    assert trade.realized_pnl == 100
    assert trade.quantity_after == -5
    assert result.history[-1].snapshot.equity == 10025


def test_no_future_data_and_defensive_copy(bars: MarketBars) -> None:
    class Inspect:
        def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
            assert context.closes.index[-1] == context.timestamp
            assert (context.closes.index <= context.timestamp).all()
            if len(context.closes) == 2:
                assert context.positions["A"].quantity == 10
                assert context.portfolio.equity == 10050
            context.closes.iloc[:, :] = 999.0
            return {"A": 10} if len(context.closes) == 1 else None

    result = BacktestEngine().run(bars, Inspect())
    assert result.history[-1].snapshot.equity == 10250
    assert bars.closes.iloc[0, 0] == 95


def test_prefix_invariance(bars: MarketBars) -> None:
    strategy = Scheduled({0: {"A": 10}, 1: {}, 2: {"B": -1}})
    engine = BacktestEngine()
    full = engine.run(bars, strategy)
    altered = bars.closes.copy()
    altered.iloc[-1, :] = 1000.0
    changed = engine.run(MarketBars(bars.opens, altered), strategy)
    short = engine.run(MarketBars(bars.opens.iloc[:3], bars.closes.iloc[:3]), strategy)
    assert full.history[:3] == changed.history[:3] == short.history
    assert full.batches[:2] == short.batches[:2]
    assert full.batches[-1].status == "filled" and short.batches[-1].status == "expired"


def test_bad_target_fails(bars: MarketBars) -> None:
    with pytest.raises(ValueError, match="Unknown target"):
        BacktestEngine().run(bars, Scheduled({0: {"Z": 1}}))


def test_run_revalidates_mutated_data(bars: MarketBars) -> None:
    bars.opens.iloc[1, 0] = float("nan")
    with pytest.raises(ValueError):
        BacktestEngine().run(bars, Scheduled({0: {"A": 10}}))


def test_fresh_portfolio_each_run(bars: MarketBars) -> None:
    engine = BacktestEngine()
    assert engine.run(bars, Scheduled({0: {"A": 10}})) == engine.run(
        bars, Scheduled({0: {"A": 10}})
    )


def test_reduction_allowed_after_insolvency() -> None:
    dates = pd.date_range("2025-01-02", periods=4)
    frame = pd.DataFrame({"A": [100.0, 100.0, 300.0, 300.0]}, index=dates)
    result = BacktestEngine(initial_cash=1000).run(
        MarketBars(frame, frame), Scheduled({0: {"A": -10}, 2: {}})
    )
    assert result.history[2].snapshot.equity == -1000
    assert result.history[3].turnover is None
    assert result.batches[-1].status == "filled"
    assert result.history[-1].snapshot.gross_exposure == 0
