# Daily backtesting and execution methodology

Step 7 connects the Step 6 portfolio ledger to chronological simulation. It is a price-only educational model, not a production trading engine. No new runtime dependencies. All prices and quantities are in a common quote currency. The portfolio ledger remains unchanged.

## Public API

```python
from quantlab.backtesting.costs import TradingCosts
from quantlab.backtesting.engine import BacktestEngine
from quantlab.backtesting.market import MarketBars
from quantlab.strategies.base import StrategyContext


class BuyAndHold:
    def on_close(self, context: StrategyContext) -> dict[str, float] | None:
        return {"AAPL": 10.0} if len(context.closes) == 1 else None


# canonical_data is the output of quantlab.data.get_market_data(...)
bars = MarketBars.from_market_data(canonical_data)
result = BacktestEngine(
    initial_cash=10_000,
    costs=TradingCosts(fixed_commission=1, commission_bps=2, slippage_bps=5),
).run(bars, BuyAndHold())
print(result.equity_frame())
```

`MarketBars(opens, closes)` accepts two complete daily price matrices: sorted unique timezone-naive midnight session labels, identical indices and normalized unique symbols in identical column order, positive finite real numeric prices. Direct callers are responsible for compatible calendars, common currency, and the price basis. `MarketBars.from_market_data` pivots the Step 4 canonical dataset, checking required fields, metadata, duplicate observations, one explicitly supplied currency, and compatible equity/ETF or crypto-only classes. It is not a replacement for Step 4 full validation. It uses **open and close**, not adjusted_close. It does not discard partial rows. Missing bars and invalid prices fail before simulation; no forward-filled marks, calendar guessing, or silent intersection. An entire omitted session for all instruments cannot be detected from the matrices alone; callers must validate the intended date coverage and actual synchronized open/close times. Initial support is for same-session instruments (e.g. US equities together, or crypto together). Mixed asset class sessions and asynchronous cross-market execution are deferred. A date is a session label, not an exact timestamp of a fill.

## Strategy semantics and event order

`Strategy` is a structural protocol; any object with `on_close(context)` is compatible. `StrategyContext` supplies a copy of the closing-price history through the current row, the current positions (defensive copy) and the close snapshot. No future rows, next open or future portfolio state are supplied. The strategy may maintain its own state; use a new instance for independent experiments. The engine cannot prevent a strategy from independently accessing future data, externally fitted models or global datasets. Fit parameters and select pairs causally in individual projects. Copying history each step is intentionally simple (quadratic data-copy overhead in history length); optimize only when necessary.

A mapping contains **absolute signed share quantities**, not trade quantities or portfolio weights. Omitted symbols target zero. `{}` requests liquidation of all holdings; `None` means no new order. Unknown symbols and nonfinite quantities fail. Fractional quantities are supported. A target is saved at close t; its signed order quantities are computed against holdings at the next supplied session open. Positive delta buys, negative sells. A zero delta is a no-op, with no fee. No same-bar fills. The first session has no pending order. On the final session a non-None target is recorded as expired, never executed at a fabricated next open. Open positions are marked to the final close and not forcibly liquidated.

For each session:

1. Value prior holdings at that day's open and calculate pre-trade equity.
2. Generate orders from the previous close's target, simulate fills from that day's opens and submit as one atomic batch to the Step 6 ledger using open marks (not closing prices).
3. If capital constraints reject the batch, record the reason and leave all holdings and cash unchanged. No partial execution, automatic resizing or retry; a later strategy signal may request another attempt.
4. Value the portfolio at that day's close; record equity, exposure and costs.
5. Supply the strategy only the observed closing-price prefix and close portfolio state. Save its new targets for the next supplied session.

## Costs and turnover

A basis point is 0.01% (1/10,000). For signed order q and opening price p:

- Execution price = p * (1 + sign(q) * slippage_bps / 10000).
- Commission = fixed_commission + abs(q * execution_price) * commission_bps / 10000.
- Slippage cost reported separately = abs(q) * abs(execution_price - p).
- Total executed notional per session = sum(abs(q * execution_price)).
- Turnover = executed notional / positive pre-trade opening equity; undefined (`None`, exported as missing) when equity is nonpositive. This is gross traded notional, not one-sided turnover.

Commission is booked as a fee by the Step 6 ledger; slippage is already reflected in fill prices and realized/unrealized P&L. Do not subtract slippage again. Rejected, expired and no-op batches have no execution costs. The default cost parameters are zero, so specify assumptions for research. Atomic execution is a modeling simplification, not a real exchange guarantee.

## Results

`BacktestResult.history` contains immutable `EquityRecord` objects, including a `PortfolioSnapshot` and per-session traded notional, turnover, commissions and slippage. `batches` contains `OrderBatch` records with signal date, execution date (None for expired), desired targets, proposed orders, accepted trades, status and rejection/expiry reason. The accepted trades wrap the Step 6 `Fill` and realized P&L records. `equity_frame()` exports close history as a Pandas DataFrame indexed by session. `initial_cash` is available for later metrics. Exposure and gross leverage are inherited from Step 6. Sharpe, drawdown, annualization, charts and result exports belong to Steps 8–9.

## Accounting and data limitations

Yahoo-reported OHLC may be split-adjusted; historical quantities are expressed in that reported-price basis. The simulator does not model splits, dividend receipts or short dividend obligations, share availability, borrow fees, FX, interest, liquidity limits, financing, automatic liquidation or brokerage-specific margin. Shorting assumes availability and uses Step 6 simplified collateral and gross leverage rules. Marked exposure can exceed the cap after market changes; there is no automatic liquidation. A risk-reducing order may still close an insolvent position. Do not interpret this as an actual executable historical trade record or total-return calculation. Adjusted-close statistical models require explicit treatment of price basis and historical adjustment availability; avoid using adjusted series as executable prices. A strategy using reported closes receives no dividend adjustment. Historical datasets may contain survivorship bias and revisions; next-open execution does not solve those problems.

## Verification

Run `uv run pytest tests/unit/test_backtest_market.py tests/unit/test_execution.py tests/unit/test_backtest_engine.py -v`, `uv run python scripts/backtest_demo.py`, and `./scripts/check.ps1` (PowerShell). Optional `uv run python scripts/backtest_demo.py --live` uses the existing Yahoo-only cache. No live data is required by automated tests.

Hand-checkable synthetic examples (starting capital 10,000):

| Session | A open | A close | B open | B close | Buy/hold equity | Pair equity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 90 | 95 | 110 | 105 | 10000 | 10000 |
| 2 | 100 | 105 | 100 | 98 | 10050 | 10171 |
| 3 | 110 | 115 | 95 | 93 | 10150 | 10367 |
| 4 | 120 | 125 | 90 | 85 | 10250 | 10367 |

Buy/hold buys 10 A at session 2 open, no fees. Scheduled pair buys 25 A and shorts 25 B at session 2 open, closes both at session 3 open, pays 2 per fill. Gross realized P&L 375; fees 8; net 367. These outcomes are deliberately constructed tests, not evidence of profitability.

## Suggested README addition

The shared `quantlab.backtesting.engine` provides a chronological, multi-asset daily backtester. Strategies implement `on_close(context)` and return absolute signed target quantities or `None` to hold. Orders execute at the following supplied session's open with configurable commissions and adverse slippage, using the existing portfolio ledger. Complete compatible daily OHLC inputs are required; missing bars raise errors. Results record dated order batches, fills, equity, exposure and costs. Run `uv run python scripts/backtest_demo.py` for deterministic examples, or add `--live` for an optional cached historical AAPL example. See [Daily Backtesting Methodology](docs/backtesting.md) for assumptions and limitations. This is a price-only educational simulator, not a live execution platform.

## Isolated verification at delivery

On Linux with Python 3.13.5 and Pandas 2.2.3, all 59 new tests passed. Coverage of the six new functional modules was 203/203 statements and 56/56 branches. The combined suite using the supplied Step 5 and Step 6 archives passed 166 tests (42 + 65 + 59). Both offline demonstrations passed and reconciled to the table above. The actual user checkout, Python 3.12, Steps 1–4 tests, Ruff, strict Mypy, package build, live Yahoo retrieval and GitHub Actions were not verified here. Run the local quality script and review its auto-fixes before committing.
