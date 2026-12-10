# Portfolio accounting and position management

Phase 0, Step 6 introduces an offline single-currency ledger that accepts simulated fills. It is not a broker, margin simulator, strategy, or backtesting engine. No external libraries or data providers are required by the accounting package.

## Public usage

```python
from quantlab.backtesting.models import Fill
from quantlab.backtesting.portfolio import Portfolio

portfolio = Portfolio(initial_cash=10_000, max_gross_leverage=1.0)
portfolio.execute_batch(
    [Fill("A", 25, 100, fee=2), Fill("B", -25, 100, fee=2)],
    {"A": 100, "B": 100},
)
state = portfolio.snapshot({"A": 110, "B": 95})
print(state.equity)  # 10371.0
print(state.unrealized_pnl)  # 375.0
```

`Fill` is a completed hypothetical execution, not an order. Positive quantity buys, negative quantity sells, including short sales. A single fill uses `execute(fill, prices)`. `execute_batch(fills, prices)` records multiple fills in sequence and accepts or rejects them as one ledger transaction. It checks capital and gross leverage at the final batch state, not after each leg. This is an educational atomicity assumption, not a claim that real markets execute both legs together. Step 7 must decide how to schedule, price and group fills; the ledger has no clock or time series. `prices` is a mapping from normalized symbol to positive finite current mark; all existing and traded symbols are required during execution, including positions being closed. Valuation requires only currently open symbols. Extra marks are ignored. There is no implicit last-price carry-forward. Fill prices may differ from marks to represent simulated slippage. Slippage is then reflected in P&L, not separately charged as a fee.

`Position`, `Fill`, `Trade`, and `PortfolioSnapshot` are immutable dataclasses. `positions` is a defensive copy of open holdings; `trades` is a tuple of accepted journal entries in input order. Each trade records the fill, gross realized P&L from that fill, cash after the fill and remaining signed quantity. The portfolio has no deposits or withdrawals; initial capital is fixed. Rejected batches leave cash, holdings, realized P&L, fees and the journal unchanged.

## Accounting equations

Let `q` be signed quantity, `p` a fill price, `m` a current mark, `a` the average entry price, and `f` a nonnegative fee.

- Cash after a fill: `cash - q*p - f`.
- Signed holdings value: `sum(q_i*m_i)`.
- Equity: `cash + signed holdings value`.
- Gross exposure: `sum(abs(q_i*m_i))`.
- Net exposure: signed holdings value.
- Unrealized gross P&L: `sum(q_i*(m_i-a_i))`.
- Realized gross P&L when closing: `closed_quantity * sign(old_quantity) * (fill_price - old_average)`.
- Total net P&L: `realized + unrealized - cumulative_fees`.
- Reconciliation (no external cash flows): `equity = initial_cash + net_pnl`.

Average cost is weighted by absolute quantities when adding to either a long or a short. Reducing a position leaves its average entry price unchanged. A reversal realizes P&L on the closed portion and establishes the fill price as the average for the residual position. Closed positions are removed. Fees are expensed immediately, not capitalized into entry price, and are excluded from gross realized/unrealized P&L to avoid double counting. The ledger uses floating point and accepts fractional quantities; it does not model exchange tick sizes, lot sizes or currency rounding. Use `-position.quantity` for an exact full close rather than a separately rounded amount. Approximate equality should be used for tests of arithmetic. A $1e-9 absolute tolerance applies to the cash and gross-exposure constraint comparisons, not to position quantities.

## Capital and leverage assumptions

Short-sale proceeds increase ledger cash but are not free capital. The simplified reserve is the current marked value of short liabilities:

```text
short_liability = sum(abs(market_value) for short positions)
available_cash = cash - short_liability
gross_leverage = gross_exposure / equity  (if equity > 0)
```

`available_cash` is unencumbered ledger cash, not a brokerage buying-power quote. Any batch containing an opening, increase, or reversal must leave positive equity, nonnegative available cash (within tolerance), and gross exposure no greater than `max_gross_leverage * equity` (default 1.0). The available-cash rule prohibits spending short collateral or borrowing cash to add risk; configuring leverage above 1 does not permit unrestricted margin borrowing. These constraints are evaluated on final positions at supplied marks, including execution costs. A batch consisting only of reductions (no opening, increase or reversal of any leg) can execute despite a breach, including insolvency, so positions can be closed. Such a close can leave negative cash/equity; high fees can worsen the deficit. Mark-to-market changes can breach limits even without trades. There is no automatic liquidation or broker margin enforcement. Gross leverage is `None` for nonpositive equity. Dollar neutrality does not imply zero risk.

## Explicit limitations and future integration

- All prices are in one common currency; no FX conversion or multi-currency cash accounts. Verify instrument currency before passing fills to the ledger.
- Price-only accounting; no dividends, splits, corporate-action share changes, financing, borrow fees, funding payments, interest, collateral haircuts, or short availability. Do not claim realistic total-return or short P&L across corporate actions without modeling them. Adjusted close is useful for signals but should not be passed off as an executable price. Yahoo-reported OHLC can already reflect split adjustments; Step 7 must state its consistent price/quantity basis, restrict examples or disclose approximations. Never mix inconsistent price bases in fills and marks.
- No fill generation, slippage model, commissions schedule, order types, liquidity, exchange calendars, stale-mark policy, timestamp validation or automatic rebalancing. Step 7 owns those decisions. A fee amount is provided by the caller; zero fees are an explicit simulation assumption.
- Batch final-state capital validation is not a model of intrabatch financing or actual simultaneous execution.
- Average-cost accounting is for research, not tax lot or regulatory reporting. Float arithmetic is not appropriate for a production monetary ledger; extreme numbers can fail validation or overflow.

## Verification and workflow

```powershell
uv run pytest tests/unit/test_positions.py tests/unit/test_portfolio.py -v
uv run python scripts/portfolio_demo.py
.\scripts\check.ps1
```

The deterministic demo opens 25 shares of A and shorts 25 shares of B at 100 each, with 2 of fees per fill. At marks A=110 and B=95, gross unrealized profit is 375 and equity is 10,371. Closing both adds another 4 of fees: final cash/equity 10,367, realized gross profit 375, cumulative fees 8, net profit 367. No actual stock prices or performance are represented.

Review and commit the package incrementally: (1) package marker, validation, models, position transitions and associated tests; (2) portfolio ledger and portfolio tests; (3) demonstration and documentation; (4) README and roadmap after local verification. Use explicit paths rather than `git add .`. Keep CI check-only and use the local auto-fixing script before committing. No dependency changes or CI modifications are required.
