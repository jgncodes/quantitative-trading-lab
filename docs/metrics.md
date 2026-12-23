# Performance and risk metrics

Phase 0, Step 8 adds a read-only evaluation layer for the Step 7 `BacktestResult`. No new dependencies or data sources are needed. All metrics are decimal values (0.05 = 5%) except monetary amounts, counts and dimensionless ratios. Undefined scalar metrics are `None` (JSON `null`), not zero or infinity. Inputs must be nonempty chronological, unique-indexed real numeric series, with no missing or infinite observations. Empty standalone inputs are rejected; a one-point equity path is valid. All equity paths start at positive capital. Returns do not include a fictitious extra first interval; the engine's first close is uninvested initial cash. All supplied observations must represent comparable successive periods, with no unacknowledged missing sessions. The engine cannot establish this solely from the index.

## Public functions

Import functions from their respective modules (the package marker deliberately has no eager exports, allowing incremental commits).

| Module | Functions |
|---|---|
| `performance` | `cumulative_return`, `periodic_returns`, `annualized_return`, `annualized_volatility`, `sharpe_ratio`, `sortino_ratio` |
| `risk` | `drawdown_series`, `maximum_drawdown`, `calmar_ratio`, `value_at_risk`, `conditional_value_at_risk` |
| `benchmark` | `alpha_beta`, `compare_benchmark` |
| `trading` | `trade_metrics` |
| `summary` | `summarize_backtest` |

## Performance conventions

For close equity values E[0] through E[m], with m intervals, periodic return is E[t]/E[t-1] - 1. Cumulative return is E[m]/E[0] - 1. CAGR is (E[m]/E[0])^(N/m) - 1, with N the explicitly specified periods per year. This uses the number of observed intervals, not calendar elapsed time. Use 252 for typical daily US-equity sessions or 365 for daily crypto, provided the supplied history is consistent with that convention. Weekly and monthly series commonly use 52 and 12. Volatility is sample standard deviation (ddof=1) times sqrt(N).

The supplied annual risk-free rate is an effective annual return (default zero); the per-period rate is (1 + annual_rate)^(1/N) - 1. It is a constant assumption, not actual historical interest earned by the portfolio. Sharpe = sqrt(N) * mean(r - rf) / sample_std(r). Sortino = sqrt(N) * mean(r - rf) / sqrt(mean(min(r - rf, 0)^2)); the denominator includes all periods, not only negative ones. The minimum acceptable return equals the per-period risk-free assumption. Zero sample variance or zero downside deviation produces `None`. Sample-risk metrics need at least two intervals; CAGR needs one. Square-root annualization assumes suitable return dynamics and does not correct serial correlation. Short histories can produce extreme or unreliable annualized values; use a meaningful out-of-sample evaluation horizon.

If any close equity becomes nonpositive, `summarize_backtest` marks `insolvent=True` and suppresses compounded growth and periodic-return-based ratios/tail metrics. Terminal P&L, cumulative return and drawdowns remain available, even below -100% return. The standalone `periodic_returns` function rejects any nonpositive equity. This flag is about observed close equity, not proof of no intraday insolvency or a brokerage liquidation event.

## Risk conventions

Drawdown is E[t]/max(E[0:t+1]) - 1, a nonpositive series. Maximum drawdown is its positive loss magnitude. It can exceed 1 if equity becomes negative. Calmar is CAGR divided by maximum drawdown over the same sample, undefined if drawdown is zero or CAGR is undefined (not a fixed 36-month version).

VaR is the historical inverse empirical CDF quantile of one-period losses L = -r at the chosen confidence level. CVaR (expected shortfall) is the mean of the worst (1-confidence) probability mass; a fractional boundary observation is weighted proportionally, even with tied losses. They are **loss-sign** quantities, and may be negative when even the worst returns are positive. No annualization, no Gaussian assumption, no prediction or loss guarantee. The implementation returns `None` for fewer than two returns; even two or three observations are grossly inadequate for reliable tail inference. Record sample size and assess statistical uncertainty before drawing conclusions.

## Benchmark conventions

Supply a benchmark equity series with exactly matching dates and a consistent currency, price/dividend basis, starting valuation convention and execution/cost assumptions. No silent date intersection or forward fill. Different starting nominal equity is allowed because returns are scale-free. Excess total return = strategy cumulative return minus benchmark cumulative return (percentage-point difference, not relative wealth ratio). Beta = cov(strategy returns, benchmark returns) / var(benchmark returns). Annualized alpha = N * (mean(strategy excess returns) - beta * mean(benchmark excess returns)). This is the arithmetic annualization of the intercept of a single-factor regression, not compounded alpha or proof of a trading edge. Alpha and beta are undefined for fewer than two returns, constant benchmark returns, or insolvency. An insolvent benchmark is rejected. Benchmark construction is caller-owned; do not compare a price-only backtest against dividend-adjusted benchmark without disclosure.

## Trading journal conventions

`trade_metrics` reads accepted fills in their execution order, not requested orders or signals. A fill is a closing event if its signed quantity opposes an existing nonzero position. This includes reductions, full closes, zero-P&L closes and reversals. A reversal counts as one closing fill, not two trades. Opening fills do not count as wins/losses; open-position P&L is unrealized. These counts are **not** full position round trips, nor pair-level outcomes. Pair legs can have different results; pair-level grouping requires strategy-specific identifiers later.

Win rate = positive gross closing-fill P&L / number of closing fills (counts, including breakeven events in the denominator). Profit factor = sum of positive realized P&L / absolute sum of negative realized P&L. It is `None` when there are no gross losses, including no closures. Gross realized P&L is at the simulated execution prices, excluding commissions. Open-position P&L and total net P&L are separate. Commissions and slippage are recorded separately and summed into `total_execution_cost`. **Do not subtract total_execution_cost from equity or gross realized P&L again**: slippage is already embedded in execution prices and fees are already deducted from equity. Cumulative turnover is the sum of the Step 7 per-session gross executed notional / pre-trade opening equity ratios; if any session is undefined, the cumulative ratio is undefined. It is not half-turnover or annualized turnover. Rejected and expired batches are separate counts.

## Example

```python
from dataclasses import asdict
import json
from quantlab.metrics.summary import summarize_backtest

# result is the BacktestResult produced by BacktestEngine.run(...).
summary = summarize_backtest(result, periods_per_year=252)
print(json.dumps(asdict(summary), indent=2, allow_nan=False))
```

Run the deterministic demonstration:

```powershell
uv run python scripts/metrics_demo.py
```

It runs a scheduled pair and a fixed-quantity buy-and-hold baseline with identical capital and commission settings, then prints a JSON-serializable summary. These artificial prices validate accounting, not strategy profitability. Reporting files/plots belong to Step 9.

## Local acceptance and review

1. Run `uv run pytest tests/unit/test_performance_metrics.py tests/unit/test_risk_metrics.py tests/unit/test_benchmark_metrics.py tests/unit/test_backtest_metrics.py -v`.
2. Run `uv run python scripts/metrics_demo.py` and verify the net profit of $367, commissions $8, gross realized P&L $375 and baseline final equity $10,623.
3. Run `./scripts/check.ps1` (PowerShell), review any automatic Ruff fixes, and verify full tests, Mypy, build and remote CI.
4. Update root README and ROADMAP; mark completion only after local verification.

Limits inherited from Step 7: single currency, price-only Yahoo OHLC, simplified short collateral, no dividends, borrow financing or market impact. Metrics cannot compensate for incomplete or biased data, look-ahead in strategy selection, or omitted trading costs.
