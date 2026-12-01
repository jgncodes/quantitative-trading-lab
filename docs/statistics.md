# Mathematical and statistical utilities

## Input and output conventions

Use a Pandas Series for one ordered asset or spread, or a DataFrame with one
column per asset and one row per observation. The Step 4 `align_prices` function
produces the latter. Inputs must be real numeric, nonempty, chronologically
ordered and uniquely indexed; column labels must be unique. NaN is permitted
unless otherwise stated; infinity is not. Outputs are float64. No functions
fill missing prices or sort inputs silently.

- `simple_returns(prices)` computes P[t]/P[t-1]-1; `log_returns(prices)`
  computes log(P[t])-log(P[t-1]). Observed prices must be strictly positive.
  Both retain the original index and labels; the first row and adjacent missing
  price pairs yield NaN. One observation is one row, not necessarily one day.
- `rolling_mean(data, window)` and `rolling_std(data, window, ddof=1)` use
  complete trailing windows of `window` rows, including the current row.
  Incomplete windows yield NaN. Standard deviation uses sample ddof=1 by
  default; ddof=0 is population standard deviation.
- `z_score(data, window, ddof=1, lag=0)` uses the rolling mean and standard
  deviation ending `lag` rows before the evaluated row. Zero standard
  deviation and insufficient history yield NaN. Use lag=1 to compare to an
  entirely prior window. Current-row statistics are available only after that
  observation is available; execute a simulated trade later, not before.
- `correlation_matrix(returns, min_observations=2)` and
  `covariance_matrix(returns, min_observations=2, ddof=1)` use a common sample
  of rows with every asset observed (complete-case deletion). This avoids
  inconsistent pairwise covariance samples but may discard many observations.
  Raise if fewer than the requested minimum remain. Constant columns have
  undefined correlations and zero covariance. A minimum of two is a numerical
  floor, not a recommended research sample size.
- `annualized_volatility(returns, periods_per_year=..., ddof=1)` returns a
  float for a single Series, using available nonmissing returns. It requires
  at least two observations and more observations than ddof. For a DataFrame,
  call it for each column. `rolling_volatility(returns, window,
  periods_per_year=..., ddof=1)` supports Series and DataFrames and requires
  complete windows. Both multiply periodic standard deviation by sqrt(N).
  Returns are fractions (0.05 = 5%), not percentages.
- `adf_test(series, maxlag=None)` and `cointegration_test(y, x, maxlag=None)`
  use Statsmodels 0.14.x with intercept and AIC-based lag selection. Require at
  least 30 complete, nonconstant observations per Series (a project-imposed
  minimum, not a guarantee of statistical power). Cointegration inputs must
  have identical indexes; explicitly align before calling. Degenerate results
  (e.g. perfectly collinear levels) raise ValueError rather than being accepted
  as trade candidates. A `TestResult` provides statistic, p_value, three critical
  values and input observation count (not the effective regression sample).
  `reject_null(alpha=0.05)` compares p-value strictly below alpha.

## Research cautions

Use adjusted close for historical equity return research when available; do not
use adjusted prices as executable fills or double-count dividends. Returns
across adjacent rows may span multiple calendar days, including weekends or
missing sessions. Aligning on common date labels does not synchronize closing
times. Use comparable return horizons and currencies for cross-asset statistics.
No exchange-calendar validation or irregular-time rescaling is performed here.
If using an inner join before calculating returns, gaps can be compressed;
choose and document a common horizon. For outer-aligned data the return helpers
will not bridge NaN observations. Do not annualize an irregular or mixed-calendar
sample blindly. Typical daily equity annualization is 252, crypto 365; the
square-root rule is approximate and presumes appropriate return dynamics.

ADF null: unit root. Engle-Granger null: no cointegration; both level series
should plausibly be I(1). ADF non-rejection does not establish I(1); inspect levels
and first differences and consider economic context, breaks, and sample size.
Cointegration is directional in this regression implementation. A p-value is
not a probability that the null is true. Correlation, stationarity tests,
cointegration, and volatility fitted on a whole dataset are descriptive, not
causal signals for its historical rows. Fit/select on formation data only, then
freeze or update using past data in a walk-forward evaluation. Account for
multiple testing when screening many pairs. There is no guarantee of reversion
or profits.

## Verification

```bash
uv run pytest tests/unit/test_statistics.py -v
uv run python scripts/statistics_demo.py
uv run python scripts/statistics_demo.py --live
```

The default demonstration is deterministic and offline; the live variant may
query Yahoo Finance through the Step 4 cache. No new provider is required.

References: [Statsmodels 0.14.6 ADF](https://www.statsmodels.org/v0.14.6/generated/statsmodels.tsa.stattools.adfuller.html),
[Engle-Granger](https://www.statsmodels.org/v0.14.6/generated/statsmodels.tsa.stattools.coint.html).
