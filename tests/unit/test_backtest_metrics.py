"""Integration with actual Step 6 and Step 7 accounting and execution"""

import json
from collections.abc import Mapping
from dataclasses import asdict, replace

import pandas as pd
import pytest

from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.backtesting.results import BacktestResult
from quantlab.metrics.summary import summarize_backtest
from quantlab.metrics.trading import trade_metrics
from quantlab.strategies.base import StrategyContext


class Scheduled:
    def __init__(self, targets: list[Mapping[str, float] | None]) -> None:
        self.targets = targets

    def on_close(self, context: StrategyContext) -> Mapping[str, float] | None:
        return self.targets[len(context.closes) - 1]


def run_prices(
    prices: list[float],
    targets: list[Mapping[str, float] | None],
    costs: TradingCosts | None = None,
) -> BacktestResult:
    frame = pd.DataFrame(
        {"A": prices}, index=pd.date_range("2025-01-01", periods=len(prices))
    )
    return BacktestEngine(costs=costs).run(MarketBars(frame, frame), Scheduled(targets))


def test_partial_closes_reversal_and_zero_pnl() -> None:
    result = run_prices(
        [100.0, 100.0, 110.0, 90.0, 90.0, 80.0, 80.0],
        [
            {"A": 10},
            {"A": 5},
            {"A": -5},
            {"A": -2},
            {},
            None,
            None,
        ],
        TradingCosts(fixed_commission=2),
    )
    t = trade_metrics(result)
    assert t.fills == 5 and t.closing_fills == 4
    assert (
        t.winning_closures == 2 and t.losing_closures == 1 and t.breakeven_closures == 1
    )
    assert t.win_rate == 0.5
    assert t.gross_profit == 70 and t.gross_loss == 50
    assert t.profit_factor == pytest.approx(1.4)
    assert t.realized_pnl == 20 and t.unrealized_pnl == 0
    assert t.commissions == 10 and t.slippage == 0
    assert t.total_execution_cost == 10
    assert t.traded_notional == 2880
    assert t.cumulative_turnover == pytest.approx(
        sum(r.turnover for r in result.history if r.turnover is not None)
    )
    s = summarize_backtest(result, periods_per_year=252)
    assert s.final_equity == 10010 and s.net_pnl == 10
    assert s.cumulative_return == pytest.approx(0.001)
    assert s.trading == t
    json.dumps(asdict(s), allow_nan=False)


def test_open_only_and_slippage() -> None:
    result = run_prices(
        [100.0, 100.0, 120.0],
        [{"A": 10}, None, None],
        TradingCosts(fixed_commission=2, slippage_bps=100),
    )
    t = trade_metrics(result)
    assert t.fills == 1 and t.closing_fills == 0
    assert t.win_rate is None and t.profit_factor is None
    assert t.unrealized_pnl == 190
    assert t.slippage == 10 and t.commissions == 2
    assert t.total_execution_cost == 12
    assert summarize_backtest(result, periods_per_year=252).net_pnl == 188


def test_rejected_and_expired() -> None:
    result = run_prices([100.0, 100.0, 100.0], [{"A": 1000}, None, {"A": 1}])
    t = trade_metrics(result)
    assert t.rejected_batches == 1 and t.expired_batches == 1
    assert t.fills == 0 and t.cumulative_turnover == 0
    assert t.win_rate is None and t.profit_factor is None


def test_no_trades_summary() -> None:
    result = run_prices([100.0, 100.0, 100.0], [None, None, None])
    s = summarize_backtest(result, periods_per_year=252)
    assert s.cumulative_return == 0 and s.annualized_return == 0
    assert s.annualized_volatility == 0 and s.maximum_drawdown == 0
    assert s.sharpe_ratio is None and s.sortino_ratio is None and s.calmar_ratio is None
    assert s.value_at_risk == 0 and s.conditional_value_at_risk == 0
    assert s.benchmark is None and not s.insolvent


def test_insolvent_summary() -> None:
    result = run_prices([100.0, 100.0, 400.0], [{"A": -50}, None, None])
    s = summarize_backtest(result, periods_per_year=252)
    assert s.insolvent and s.final_equity == -5000
    assert s.cumulative_return == -1.5 and s.maximum_drawdown == 1.5
    assert s.annualized_return is None and s.annualized_volatility is None
    assert s.sharpe_ratio is None and s.value_at_risk is None
    assert s.trading.cumulative_turnover is None


def test_summary_with_benchmark() -> None:
    result = run_prices([100.0, 100.0, 120.0], [{"A": 10}, None, None])
    bench = pd.Series(
        [100.0, 100.0, 120.0], index=[r.timestamp for r in result.history]
    )
    s = summarize_backtest(result, periods_per_year=252, benchmark_equity=bench)
    assert s.benchmark is not None
    assert s.benchmark.beta == pytest.approx(0.1)
    assert s.benchmark.excess_total_return == pytest.approx(-0.18)


def test_one_session() -> None:
    result = run_prices([100.0], [None])
    s = summarize_backtest(result, periods_per_year=252)
    assert s.observations == 1 and s.annualized_return is None
    assert s.annualized_volatility is None and s.value_at_risk is None


def test_empty_and_mismatched_initial() -> None:
    result = run_prices([100.0], [None])
    with pytest.raises(ValueError):
        summarize_backtest(replace(result, initial_cash=1), periods_per_year=252)
    empty = replace(result, history=())
    with pytest.raises(ValueError):
        summarize_backtest(empty, periods_per_year=252)
    with pytest.raises(ValueError):
        trade_metrics(empty)


def test_bad_summary_parameters() -> None:
    result = run_prices([100.0], [None])
    with pytest.raises(ValueError):
        summarize_backtest(result, periods_per_year=252, confidence=1.0)
    with pytest.raises(ValueError):
        summarize_backtest(result, periods_per_year=252, annual_risk_free_rate=-1.0)
