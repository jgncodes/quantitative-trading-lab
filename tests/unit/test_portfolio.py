"""Hand-calculated multi-asset accounting and atomicity tests."""

from dataclasses import FrozenInstanceError

import pytest

from quantlab.backtesting.models import Fill
from quantlab.backtesting.portfolio import Portfolio, PortfolioConstraintError


def assert_reconciles(portfolio, prices):
    state = portfolio.snapshot(prices)
    assert state.equity == pytest.approx(state.cash + state.holdings_value)
    assert state.equity == pytest.approx(portfolio.initial_cash + state.net_pnl)
    assert state.net_pnl == pytest.approx(
        state.realized_pnl + state.unrealized_pnl - state.total_fees
    )
    assert state.cash == pytest.approx(
        portfolio.initial_cash
        - sum(t.fill.quantity * t.fill.price + t.fill.fee for t in portfolio.trades)
    )
    assert state.available_cash == pytest.approx(state.cash - state.short_liability)
    assert state.gross_exposure >= abs(state.net_exposure) - 1e-9


def test_empty_portfolio():
    portfolio = Portfolio(1000)
    state = portfolio.snapshot({})
    assert state.equity == state.cash == state.available_cash == 1000
    assert state.net_pnl == state.gross_exposure == state.gross_leverage == 0
    assert portfolio.positions == {}
    assert portfolio.trades == ()


def test_long_lifecycle_with_fees():
    portfolio = Portfolio(10000)
    portfolio.execute(Fill("A", 10, 100, 2), {"A": 100})
    portfolio.execute(Fill("A", 20, 115, 3), {"A": 115})
    assert portfolio.cash == 6695
    assert portfolio.positions["A"].average_entry_price == pytest.approx(110)
    trade = portfolio.execute(Fill("A", -10, 120, 1), {"A": 120})
    assert trade.realized_pnl == pytest.approx(100)
    assert trade.quantity_after == 20
    state = portfolio.snapshot({"A": 125})
    assert state.cash == 7894
    assert state.unrealized_pnl == pytest.approx(300)
    assert state.equity == 10394
    assert_reconciles(portfolio, {"A": 125})
    portfolio.execute(Fill("A", -20, 125, 4), {"A": 125})
    assert portfolio.positions == {}
    state = portfolio.snapshot({})
    assert state.realized_pnl == pytest.approx(400)
    assert state.total_fees == 10
    assert state.equity == 10390
    assert_reconciles(portfolio, {})


def test_short_lifecycle():
    portfolio = Portfolio(10000)
    portfolio.execute(Fill("A", -20, 100, 2), {"A": 100})
    assert portfolio.cash == 11998
    assert portfolio.snapshot({"A": 100}).equity == 9998
    state = portfolio.snapshot({"A": 80})
    assert state.short_liability == 1600
    assert state.unrealized_pnl == 400
    assert state.equity == 10398
    portfolio.execute(Fill("A", 5, 80, 1), {"A": 80})
    assert portfolio.positions["A"].quantity == -15
    portfolio.execute(Fill("A", 15, 120, 2), {"A": 120})
    state = portfolio.snapshot({})
    assert state.realized_pnl == -200
    assert state.total_fees == 5
    assert state.equity == 9795
    assert_reconciles(portfolio, {})


def test_dollar_neutral_pair():
    portfolio = Portfolio(10000)
    portfolio.execute_batch(
        [Fill("A", 25, 100, 2), Fill("B", -25, 100, 2)], {"A": 100, "B": 100}
    )
    state = portfolio.snapshot({"A": 100, "B": 100})
    assert state.cash == 9996
    assert state.net_exposure == 0
    assert state.gross_exposure == 5000
    assert state.gross_leverage == pytest.approx(5000 / 9996)
    state = portfolio.snapshot({"A": 110, "B": 95})
    assert state.equity == 10371
    assert state.unrealized_pnl == 375
    assert_reconciles(portfolio, {"A": 110, "B": 95})
    portfolio.execute_batch(
        [Fill("A", -25, 110, 2), Fill("B", 25, 95, 2)], {"A": 110, "B": 95}
    )
    assert portfolio.snapshot({}).equity == 10367
    assert_reconciles(portfolio, {})


def test_reversal_and_fractional_positions():
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", 1.5, 100), {"A": 100})
    trade = portfolio.execute(Fill("A", -2, 120, 1), {"A": 120})
    assert trade.realized_pnl == 30
    assert portfolio.positions["A"].quantity == -0.5
    assert portfolio.positions["A"].average_entry_price == 120
    assert_reconciles(portfolio, {"A": 110})


def test_fill_price_distinct_from_mark():
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", 2, 101, 1), {"A": 100})
    state = portfolio.snapshot({"A": 100})
    assert state.cash == 797
    assert state.equity == 997
    assert state.unrealized_pnl == -2
    assert state.total_fees == 1
    assert_reconciles(portfolio, {"A": 100})


@pytest.mark.parametrize("cash", [0, -1, float("nan"), float("inf"), True])
def test_invalid_initial_cash(cash):
    with pytest.raises(ValueError):
        Portfolio(cash)


@pytest.mark.parametrize("leverage", [0, -1, float("inf"), float("nan"), True])
def test_invalid_leverage(leverage):
    with pytest.raises(ValueError):
        Portfolio(1000, max_gross_leverage=leverage)


def test_cash_and_fee_constraints():
    portfolio = Portfolio(1000)
    with pytest.raises(PortfolioConstraintError, match="cash"):
        portfolio.execute(Fill("A", 10, 100, 1), {"A": 100})
    assert portfolio.cash == 1000
    assert portfolio.trades == ()
    assert portfolio.positions == {}
    portfolio.execute(Fill("A", 10, 100), {"A": 100})
    assert portfolio.snapshot({"A": 100}).available_cash == 0


def test_short_proceeds_cannot_finance_long():
    portfolio = Portfolio(1000, max_gross_leverage=3)
    portfolio.execute(Fill("A", -10, 100), {"A": 100})
    assert portfolio.cash == 2000
    assert portfolio.snapshot({"A": 100}).available_cash == 1000
    with pytest.raises(PortfolioConstraintError, match="cash"):
        portfolio.execute(Fill("B", 15, 100), {"A": 100, "B": 100})
    assert len(portfolio.trades) == 1


def test_leverage_constraint_and_atomic_batch():
    portfolio = Portfolio(1000)
    with pytest.raises(PortfolioConstraintError, match="leverage"):
        portfolio.execute_batch(
            [Fill("A", 7, 100), Fill("B", -7, 100)], {"A": 100, "B": 100}
        )
    assert portfolio.cash == 1000
    assert not portfolio.positions
    assert not portfolio.trades
    portfolio = Portfolio(1000, max_gross_leverage=1.5)
    portfolio.execute_batch(
        [Fill("A", 7, 100), Fill("B", -7, 100)], {"A": 100, "B": 100}
    )
    assert portfolio.snapshot({"A": 100, "B": 100}).gross_leverage == 1.4


def test_reduction_allowed_after_market_breach():
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", -10, 100), {"A": 100})
    assert portfolio.snapshot({"A": 150}).gross_leverage == 3
    with pytest.raises(PortfolioConstraintError):
        portfolio.execute(Fill("A", -1, 150), {"A": 150})
    portfolio.execute(Fill("A", 1, 150), {"A": 150})
    assert portfolio.positions["A"].quantity == -9
    portfolio.execute(Fill("A", 9, 150), {"A": 150})
    assert portfolio.snapshot({}).equity == 500
    assert_reconciles(portfolio, {})


def test_insolvent_short_can_close_but_not_open():
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", -10, 100), {"A": 100})
    state = portfolio.snapshot({"A": 250})
    assert state.equity == -500
    assert state.gross_leverage is None
    with pytest.raises(PortfolioConstraintError, match="equity"):
        portfolio.execute(Fill("A", -1, 250), {"A": 250})
    portfolio.execute(Fill("A", 10, 250), {"A": 250})
    assert portfolio.snapshot({}).cash == -500
    assert_reconciles(portfolio, {})


@pytest.mark.parametrize("mark", [0, -1, float("nan"), float("inf"), True])
def test_bad_marks_are_rejected_without_mutation(mark):
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", 1, 100), {"A": 100})
    before = portfolio.snapshot({"A": 100})
    with pytest.raises(ValueError):
        portfolio.snapshot({"A": mark})
    with pytest.raises(ValueError):
        portfolio.execute(Fill("B", 1, 10), {"A": 100, "B": mark})
    assert portfolio.snapshot({"A": 100}) == before
    assert len(portfolio.trades) == 1


def test_missing_marks_and_empty_batch():
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", 1, 100), {"A": 100})
    with pytest.raises(ValueError, match="A"):
        portfolio.snapshot({})
    with pytest.raises(ValueError, match="A"):
        portfolio.execute(Fill("B", 1, 100), {"B": 100})
    with pytest.raises(ValueError, match="B"):
        portfolio.execute(Fill("B", 1, 100), {"A": 100})
    with pytest.raises(ValueError, match="At least one"):
        portfolio.execute_batch([], {"A": 100})
    assert len(portfolio.trades) == 1


def test_journal_and_position_protection():
    portfolio = Portfolio(1000)
    trade = portfolio.execute(Fill("A", 1, 100), {"A": 100})
    portfolio.positions.clear()
    assert portfolio.positions["A"].quantity == 1
    with pytest.raises(FrozenInstanceError):
        trade.cash_after = 0
    assert portfolio.trades == (trade,)
    assert portfolio.initial_cash == 1000
    assert portfolio.max_gross_leverage == 1


def test_atomic_batch_rebalances_using_final_state():
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", 10, 100), {"A": 100})
    # First leg alone would exceed available cash, but final batch is funded.
    portfolio.execute_batch(
        [Fill("B", 10, 100), Fill("A", -10, 100)], {"A": 100, "B": 100}
    )
    assert portfolio.cash == 0
    assert set(portfolio.positions) == {"B"}
    assert_reconciles(portfolio, {"B": 100})


def test_failed_batch_preserves_existing_state_and_journal():
    portfolio = Portfolio(1000)
    portfolio.execute(Fill("A", 1, 100, 1), {"A": 100})
    state = portfolio.snapshot({"A": 110})
    journal = portfolio.trades
    with pytest.raises(PortfolioConstraintError):
        portfolio.execute_batch(
            [Fill("A", -1, 110, 1), Fill("B", 100, 100, 1)], {"A": 110, "B": 100}
        )
    assert portfolio.snapshot({"A": 110}) == state
    assert portfolio.trades == journal
