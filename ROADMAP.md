# Quantitative Trading Lab — Development Roadmap

> Living project document. Keep this file at the root of the GitHub repository and update it after each completed development step or significant design decision. It is the primary handoff document for continuing development in a new ChatGPT or Codex conversation.

| Project information | Status |
| --- | --- |
| Proposed repository name | `quantitative-trading-lab` |
| Purpose | Educational quantitative finance research and software engineering portfolio |
| Language | Python 3.12 |
| Market data provider | `yfinance` only |
| Current phase | Core infrastructure implemented; transition to Phase 1 — Traditional statistical trading projects |
| Current step | Step 10 implementation complete; Project 01 — Pairs Trading is next |
| Phase 0 progress | 10/10 implementation steps delivered; final local acceptance evidence partly unreported |
| First strategy project | Project 01 — Pairs Trading |
| Last updated | 2026-12-23 |

Step 1 is complete based on the user's confirmation on 2026-11-24 and terminal screenshots showing successful editable installation, local import and package builds. Step 2 is complete per the user’s confirmation on 2026-11-24. Exact local test counts, coverage, remote CI results and commit hash were not independently inspected. Step 3 is complete per the user’s confirmation on 2026-11-25; exact test counts, live demo output, CI and commit hash were not supplied. Step 4 is treated as complete based on the user’s readiness to advance to Step 5 on 2026-11-30; exact local tests, Parquet demo, coverage, CI and commit hash were not independently inspected. Step 5 is complete per the user’s confirmation on 2026-12-01; individual local results and commit hashes were not supplied. Step 6 is treated as complete based on the user’s readiness to advance on 2026-12-09; exact local verification was not supplied. Step 7 is treated as complete based on the user’s readiness to advance on 2026-12-16; exact local verification was not supplied. Step 8 is treated as complete based on the user’s readiness to advance to Step 9 on 2026-12-22; exact local checks and CI were not supplied. Step 9 is treated as complete based on the user’s readiness to advance to Step 10 on 2026-12-22. The user showed two Mypy no-untyped-call errors for Matplotlib date constructors; a targeted fix was provided, but exact rerun, local test, coverage and CI results were not supplied. Step 10 implementation is treated as complete based on the delivered integration suite, reviewed timestamp corrections, and the user's report that Step 10 work and subsequent fixes are being consolidated into one push. The two final root documentation files are prepared as replacement copies; their installation/commit is not yet observed. The user's full local quality-check output, successful live equity/crypto rerun, coverage, clean checkout and remote CI results were not provided. Do not equate implementation completion with verified acceptance. See the development log for evidence and remaining uncertainties.

## 1. Project vision

Build one public GitHub repository containing independent quantitative finance experiments, progressing from basic statistical trading to portfolio optimization, machine learning, deep learning and reinforcement learning. Each project should teach a distinct concept and reuse a shared, tested Python research framework.

The repository is intended to:

- Develop practical knowledge of how quantitative trading strategies work, including why they fail.
- Apply statistics, mathematics, optimization, software engineering and machine learning to real historical market data.
- Support equities, ETFs, cryptocurrencies and other instruments available through Yahoo Finance, without restricting research to crypto.
- Compare strategies using reproducible experiments, realistic assumptions, appropriate baselines and out-of-sample evaluation.
- Demonstrate professional engineering through modular design, tests, documentation, continuous integration and version control.
- Eventually publish a research dashboard on GitHub Pages if useful.

**Scope:** This is a learning and historical research platform, not a production trading system or a recommendation to trade real capital. No live brokerage integration or automatic real-money execution is planned for Phase 0.

## 2. Agreed development decisions

| Decision | Rationale |
| --- | --- |
| Use only `yfinance` initially | No API keys; one source for many asset classes; less integration overhead. |
| Daily historical data first | Simpler, appropriate for initial statistical strategies; avoids unsupported microstructure claims. |
| Build the core before strategy projects | Reuse data collection, accounting, backtesting, metrics and reporting. |
| Use a Python `src/` package layout | Keep shared functionality importable and testable. |
| Develop incrementally | Implement one step, test it, document it, commit it, then move on. |
| Configure CI early | Tests and quality checks are part of development, not an afterthought. |
| Keep CI offline | Mock Yahoo Finance calls and use deterministic synthetic fixtures. |
| Implement an educational backtester | Learn execution and accounting mechanics directly; cross-check against known results and, later, other tools if useful. |
| Keep strategies independent | Projects may depend on `quantlab`, but not on one another. |
| Start with Pairs Trading | This was the original motivation for the repository, even though simpler strategies exist. |
| Avoid premature abstractions | No multi-provider interface, unused dependencies or complex infrastructure until justified. |

## 3. Initial technology stack

| Component | Technology |
| --- | --- |
| Language | Python 3.12 |
| Packaging and dependency management | `pyproject.toml`, `uv`, `uv.lock` |
| Market data | `yfinance` |
| Numerical computing | NumPy |
| Data processing | Pandas |
| Local storage | PyArrow / Parquet |
| Statistics | SciPy, Statsmodels |
| Initial optimization | SciPy |
| Visualization | Matplotlib |
| Configuration | PyYAML |
| Tests and coverage | Pytest, pytest-cov |
| Linting and formatting | Ruff |
| Type checking | Mypy |
| Continuous integration | GitHub Actions |
| Exploratory analysis | Jupyter (when needed) |

Install dependencies as the relevant step requires them. Heavy ML/RL libraries, additional data providers, databases, live execution and web dashboard dependencies are deferred. Commit the lockfile for reproducibility. No API credentials are needed for the initial data source.

## 4. Target repository architecture

This is a target layout, not a requirement to create every file in Step 1. Add modules when they have real functionality and tests.

```text
quantitative-trading-lab/
├── README.md
├── ROADMAP.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .github/
│   └── workflows/
│       └── ci.yml
├── src/
│   └── quantlab/
│       ├── __init__.py
│       ├── data/
│       │   ├── loader.py
│       │   ├── cache.py
│       │   ├── schema.py
│       │   ├── preprocessing.py
│       │   └── validation.py
│       ├── statistics/
│       │   ├── returns.py
│       │   ├── rolling.py
│       │   ├── correlation.py
│       │   ├── stationarity.py
│       │   └── volatility.py
│       ├── backtesting/
│       │   ├── _validation.py
│       │   ├── models.py
│       │   ├── positions.py
│       │   ├── portfolio.py
│       │   ├── market.py
│       │   ├── results.py
│       │   ├── engine.py
│       │   ├── execution.py
│       │   └── costs.py
│       ├── metrics/
│       │   ├── performance.py
│       │   ├── risk.py
│       │   ├── trading.py
│       │   ├── benchmark.py
│       │   └── summary.py
│       ├── strategies/
│       │   └── base.py
│       └── visualization/
│           ├── exports.py
│           ├── plots.py
│           └── reports.py
├── projects/
│   └── 01_pairs_trading/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── data/
│   ├── raw/
│   ├── processed/
│   └── cache/
├── configs/
│   └── default.yaml
└── docs/
    ├── architecture.md
    ├── methodology.md
    ├── metrics.md
    ├── reporting.md
    ├── phase0_validation.md
    ├── phase0_completion.md
    └── phase0_readme.md
```

Core data flow:

```text
Yahoo Finance (yfinance)
    -> data loader
    -> validation, normalization and local cache
    -> strategy (signals or target positions)
    -> execution and portfolio accounting
    -> backtest results
    -> performance metrics and research reports
```

Only the data layer should directly call `yfinance`. Strategies receive standardized data rather than downloading it themselves. Separate strategy decisions from simulated execution. Keep the core independent of individual experiments.

## 5. Phase 0 — Core infrastructure

### Progress tracker

| Step | Deliverable | Status | Estimated focused effort |
| --- | --- | --- | --- |
| 1 | Repository initialization and Python packaging | Complete | 1–2 hours |
| 2 | Testing infrastructure and GitHub Actions | Complete | 1–2 hours |
| 3 | Historical market data collection | Complete | 1–2 hours |
| 4 | Data validation, preprocessing and caching | Complete (user progression) | 2–3 hours |
| 5 | Mathematical and statistical utilities | Complete (user confirmation) | 2–4 hours |
| 6 | Portfolio accounting and position management | Complete (user progression) | 3–5 hours |
| 7 | Backtesting and execution engine | Complete (user progression) | 4–8 hours |
| 8 | Performance and risk metrics | Complete (user progression) | 3–5 hours |
| 9 | Visualization and reporting | Complete (user progression) | 2–4 hours |
| 10 | End-to-end validation and documentation | Implementation complete; local acceptance evidence pending | 2–3 hours |

**Estimated total: 21–38 focused hours.** This is a rough estimate for an initial educational framework, not a deadline or a production-quality implementation estimate. Difficult data or accounting edge cases may require additional work.

Track implementation completion separately from acceptance. A step may be implemented and delivered while the full local acceptance evidence is still pending. Mark individual acceptance checks complete only after their results are verified or explicitly confirmed by the user. Record partial implementation, blocked checks and approved deferrals in the development log.

### Step 1 — Repository initialization and Python packaging

- [x] Create or initialize the Git repository and establish the root directory structure.
- [x] Configure Python 3.12 and a local virtual environment using `uv`.
- [x] Create `pyproject.toml` and the minimal installable `src/quantlab` package.
- [x] Generate and commit `uv.lock`.
- [x] Add `.gitignore` (virtual environments, caches, local data, generated artifacts and secrets).
- [x] Add initial README, this roadmap and basic contribution guidance.
- [x] Add an open-source license before publishing (LICENSE file visible in Git status; exact license text not inspected).
- [x] Verify a clean environment can install and import the package.
- [x] Commit the verified scaffold.

**Acceptance:** a clean checkout can install the package, import `quantlab` and follow documented setup instructions. No strategy implementation is required yet.

Completion is user-confirmed. Screenshots independently show Python 3.12.9, successful editable installation, import from `src/quantlab/__init__.py`, and both distribution builds. The final clean-environment retry, staged file review and commit hash were not separately shown.

Suggested commit: `chore: initialize quantitative trading research package`

### Step 2 — Testing infrastructure and GitHub Actions

- [x] Configure Pytest, pytest-cov, Ruff and Mypy in `pyproject.toml`.
- [x] Establish `tests/unit`, `tests/integration` and `tests/fixtures`.
- [x] Add a minimal package smoke test.
- [x] Create `.github/workflows/ci.yml` for pushes and pull requests.
- [x] Install locked dependencies and run linting, formatting, tests, coverage and type checks (using documented scope).
- [x] Ensure default CI needs neither network market-data requests nor credentials.
- [x] Verify checks locally (completion user-confirmed).
- [ ] Independently record GitHub Actions results when available; remote status was not supplied.

**Acceptance:** repeatable local checks pass; CI is configured and actual GitHub status is recorded when available. Introduce coverage thresholds once meaningful core functionality exists.

Completion is user-confirmed. The planned Windows PowerShell script `scripts/check.ps1` was upgraded to apply safe Ruff lint fixes and formatting locally, then recheck lint/format before Mypy, tests, coverage and build. CI remains check-only. Exact script contents, CI outcome, coverage and commit hash were not independently inspected.

Suggested commit: `ci: establish automated tests and code quality checks`

### Step 3 — Historical market data collection

- [x] Implement the isolated `yfinance` loader for one or multiple tickers, date ranges and daily frequency.
- [x] Normalize single-ticker and multi-ticker response layouts.
- [x] Handle invalid requests, empty results, partial ticker failures and network errors explicitly.
- [x] Define start/end-date semantics (Yahoo download end dates are exclusive) and price-adjustment behavior explicitly.
- [x] Support equities, ETFs and crypto ticker formats.
- [x] Write mocked provider tests with no live calls in CI.
- [ ] Independently record the optional live stock/crypto smoke check output when available (not supplied).

**Acceptance:** the loader returns predictable data for supported instruments and clear errors for failed requests. No other market data provider is added.

Implementation plan (Step 3 user-confirmed complete; exact implementation and verification outputs not independently inspected):

- Install `yfinance`, `pandas`, `numpy` and development-only `pandas-stubs` using uv.
- Add `src/quantlab/data/__init__.py`, `loader.py`, `exceptions.py`, `tests/unit/test_data_loader.py` and `scripts/download_demo.py`.
- Public API: `load_historical_data(tickers, start_date, end_date) -> dict[str, pandas.DataFrame]`; one or multiple tickers; uppercase normalized symbols; daily frequency only; inclusive start and exclusive end dates.
- Request ticker-first MultiIndex columns explicitly and handle flat columns for a single ticker. Preserve Yahoo field names, separate Adj Close, and per-ticker observations; omit missing-close rows (including padding from combined calendars). Never forward-fill. Use explicit `auto_adjust=False`, `actions=False`, `ignore_tz=True`, `threads=False` and timeout. Reject missing/all-empty ticker responses rather than silently return partial data.
- Define `MarketDataError` for provider/response failures; invalid arguments raise `ValueError`.
- Keep cache, canonical long-form schema, comprehensive validation, currency and corporate action policies in Step 4. Yahoo close/OHLC are not assumed to be original executable prices.
- Run mocked tests offline with the existing local quality script and CI. Run manual demo separately; do not commit raw data.

Suggested commit: `feat: implement Yahoo Finance historical data loader`

### Step 4 — Data validation, preprocessing and Parquet caching

Status: treated as complete on user progression. Individual checklist boxes remain unchecked because local verification evidence was not supplied.

- [ ] Define a canonical long-form data schema and validate required fields.
- [ ] Normalize dates/timestamps, sort observations, detect duplicates and validate numeric prices.
- [ ] Preserve unavailable data as missing; do not silently invent prices, volume or trading bars.
- [ ] Document adjustment policy for splits, dividends, total-return proxies and execution prices.
- [ ] Distinguish equity sessions from 24/7 crypto observations; do not fill market closures as tradable bars.
- [ ] Implement Parquet cache with request identity, metadata, cache refresh and clear handling of corrupted entries.
- [ ] Test round-trips, cache hits/misses, validation and alignment on synthetic data.
- [ ] Keep raw and cached market data local and out of Git.

Initial schema (exact implementation to be finalized during this step):

| Field | Description |
| --- | --- |
| `timestamp` | Normalized observation time or session label, with documented convention |
| `symbol` | Yahoo Finance ticker |
| `asset_class` | Equity, ETF, crypto or another supported classification |
| `open`, `high`, `low`, `close` | OHLC fields with documented adjustment policy |
| `adjusted_close` | Adjusted series when available under the selected request mode |
| `volume` | Reported volume, nullable where unavailable |
| `currency` | Quote currency when known |
| `source` | `yfinance` |

Set `auto_adjust` explicitly rather than relying on changing defaults. Do not confuse adjusted series with raw executable prices, or count dividends twice. Do not aggregate assets in different currencies without an explicit conversion method; initial portfolio tests can use USD instruments.

Implementation record (code supplied as `phase0_step4.zip`; Step 4 treated as complete based on user progression; individual local acceptance checks below were not independently inspected):

- Install `pyarrow` with `uv add pyarrow`. Keep `yfinance` as the only data provider. Preserve the Step 3 `load_historical_data` API and existing tests.
- Add `src/quantlab/data/schema.py`, `validation.py`, `preprocessing.py`, `cache.py`, `tests/unit/test_market_data.py`, `scripts/cache_demo.py`, and `docs/data_sources.md`. Update `data/__init__.py` to export the new functions if desired; keep existing exports.
- `Instrument(symbol, asset_class, currency=None)` takes researcher-supplied metadata (not inferred or independently verified). Normalize to canonical `timestamp`, `symbol`, `asset_class`, `open`, `high`, `low`, `close`, `adjusted_close`, `volume`, `currency`, `source` columns. Validate positive finite prices, nonnegative volume, OHLC bounds with rounding tolerance, duplicate keys, required values and per-symbol metadata. Optional fields stay missing. Negative-price instruments are outside this initial schema.
- Treat daily dates as timezone-naive midnight session labels (not executable timestamps). Preserve local date when removing timezone; reject intraday labels. `align_prices` supports observed-date inner intersection and outer union without filling; default field is `adjusted_close`, and users must explicitly select `close` if adjusted data is unavailable. No full exchange-calendar validation, same-instant cross-asset alignment or FX conversion yet.
- `get_market_data(instruments, start_date, end_date, cache_dir=Path("data/cache"), refresh=False)` wraps the existing loader and returns canonical data. Key uses sorted instruments, metadata, dates, schema version and fixed options. Each entry has a Parquet file and JSON manifest recording request, retrieval time, row count and SHA-256 checksum. Validate content on reads, explicitly refresh invalid entries, stage writes before replacement, and assume one writer at a time. No TTL or range merging. Cache snapshots are not point-in-time archives or proof of complete session coverage.
- Preserve reported OHLC and separately reported adjusted close. No invented prices, dividends or corporate-action accounting; adjusted close is not an execution price. Step 6/7 must define simulation policy.
- Proposed test file contains 23 cases; 15 non-Parquet cases passed in the assistant's isolated Pandas 2.2.3 environment with temporary Step 3 loader/exceptions stand-ins. Eight Parquet-dependent cases were not run because PyArrow is not installed there. Actual repository, local dependency versions, strict Mypy/Ruff, Windows CI, and live demo have not been verified. These were the original verification requirements. The user subsequently indicated readiness for Step 5; exact local verification outputs were not supplied.

**Acceptance:** normalized data can be cached, loaded and validated consistently, with documented calendar and adjustment semantics.

Suggested commit: `feat: normalize and cache historical market data`

### Step 5 — Mathematical and statistical utilities

- [x] Implement simple and logarithmic returns.
- [x] Implement rolling means, standard deviations and Z-scores.
- [x] Implement return correlation and covariance matrices.
- [x] Implement volatility and annualization with explicit frequency conventions.
- [x] Add ADF and Engle-Granger cointegration helpers where appropriate.
- [x] Test known values, constant series, missing values, insufficient history and invalid inputs.
- [x] Ensure rolling calculations only use information available at the evaluation time.

Implementation supplied as `phase0_step5.zip` (Step 5 complete per user confirmation):

- Add `scipy` and `statsmodels>=0.14.6,<0.15` with `uv add scipy "statsmodels>=0.14.6,<0.15"`. The Statsmodels constraint preserves the tested 0.14.x tuple-return interface. Add a scoped Mypy missing-import override for `statsmodels` and `statsmodels.*` if needed; do not weaken strict checking globally.
- Add `src/quantlab/statistics/{__init__,_validation,returns,rolling,correlation,volatility,stationarity}.py`, `tests/unit/test_statistics.py`, `scripts/statistics_demo.py`, and `docs/statistics.md`. Do not replace Step 4 data files, existing tests, workflows, or lockfile. The local check script continues applying safe Ruff fixes and formatting; CI remains check-only.
- Public API: `simple_returns`, `log_returns`, `rolling_mean`, `rolling_std`, `z_score`, `correlation_matrix`, `covariance_matrix`, `annualized_volatility`, `rolling_volatility`, `adf_test`, `cointegration_test`, and `TestResult`. Returns and rolling helpers support Series and DataFrames, preserve labels, reject invalid inputs and never fill gaps. Window defaults require full trailing windows; sample standard deviation uses ddof=1. Z-score supports lag=0 or a prior window (lag=1); zero variance yields NaN.
- Correlation and covariance use common complete return rows with a configurable minimum. Volatility requires explicit periods_per_year; scalar annualized volatility accepts one Series and rolling volatility supports Series/DataFrames. Do not equate adjacent observations with equal elapsed time or align different markets as simultaneous merely because their session dates match.
- ADF and Engle-Granger tests use intercept and AIC lag selection; require at least 30 nonconstant complete observations; cointegration requires identical indexes. Degenerate nonfinite test results are rejected. Result includes test statistic, p-value, 1/5/10% critical values, input count, and reject_null method. I(1) assumption, multiple testing, formation-only fitting and no look-ahead execution are documented. This step does not select pairs or implement trading strategies.
- Isolated verification: 42/42 new tests passed on Linux Python 3.13.5, NumPy 2.3.5, Pandas 2.2.3, SciPy 1.17.0, Statsmodels 0.14.6; 144/151 statements covered (~95%) for statistics package alone. Synthetic demo ran successfully. Ruff/Mypy unavailable in assistant environment; Python 3.12, live demo, complete repository and GitHub Actions not verified. Run `uv run pytest tests/unit/test_statistics.py -v`, `uv run python scripts/statistics_demo.py`, `uv run python scripts/statistics_demo.py --live`, then `./scripts/check.ps1` (PowerShell) and check CI. User confirmed completion on 2026-12-01; exact local results remain unreported. The checklist reflects that confirmation, not independent execution of the local repository.

**Acceptance:** statistical outputs match hand-calculated or trusted reference examples, and edge cases have documented behavior.

Suggested commit: `feat: add tested quantitative statistical utilities`

### Step 6 — Portfolio accounting and position management

- [ ] Define cash, signed positions, holdings value and total portfolio equity.
- [ ] Support multiple assets and long/short positions.
- [ ] Track trades, position changes, realized/unrealized P&L as appropriate and transaction costs.
- [ ] Define gross and net exposure, sizing and leverage assumptions.
- [ ] Define behavior for missing prices, insufficient buying power and short proceeds.
- [ ] Document the corporate action and short-financing treatment used by the initial simulation.
- [ ] Test cash conservation, long/short P&L, position closing, fees and multi-asset accounting with hand-worked fixtures.

Implementation supplied as `phase0_step6.zip` (Step 6 treated as complete on 2026-12-09; local evidence not independently inspected):

- New files: `src/quantlab/backtesting/{__init__,_validation,models,positions,portfolio}.py`, `tests/unit/{test_positions,test_portfolio}.py`, `scripts/portfolio_demo.py`, `docs/portfolio.md`. No existing package files, dependencies, CI workflows or lockfile require replacement. Import `Fill` from `quantlab.backtesting.models` and `Portfolio` and `PortfolioConstraintError` from `quantlab.backtesting.portfolio`. Package marker intentionally has no eager imports so partial commits are importable.
- Signed fractional quantities; immutable `Fill`, `Position`, `Trade`, `PortfolioSnapshot`; pure `apply_fill` implements weighted average cost, reductions, closure and reversals. Fee amounts are supplied by the caller, expensed immediately and tracked separately from gross realized/unrealized price P&L. Equity = initial cash + realized + unrealized − fees; no deposits/withdrawals.
- `Portfolio(initial_cash, max_gross_leverage=1.0)` supports `execute`, atomic `execute_batch`, `snapshot`, defensive positions and immutable journal. Explicit finite positive marks for every held and traded symbol (normalized keys); missing marks raise errors. No stale prices or implicit mark carry-forward. Fill prices may differ from marks. Batch capital checks occur at final state, not each leg. A rejected batch does not change the ledger.
- Simplified single-currency capital policy: available cash = cash − current marked short liability; no spending short collateral or cash borrowing to add risk. Batches containing any opening/increase/reversal require positive equity, nonnegative available cash and gross exposure within the configurable leverage cap (absolute 1e-9 monetary tolerance). Pure reductions may proceed despite breach or insolvency, even leaving negative cash/equity; no automatic liquidation. Gross leverage is None at nonpositive equity. Not a realistic brokerage margin model.
- Price-only accounting: no dividends, splits, FX, financing, borrow fees, interest or short availability. Step 7 must define a consistent price/quantity basis, explicit execution timing, missing-bar/stale-mark policy, and document corporate action approximations. Do not treat adjusted close as an executable price or assume Yahoo-reported OHLC is unadjusted original execution data. No time scheduling, orders or strategy logic in Step 6.
- Verification performed in isolated Linux Python 3.13.5: 65/65 tests passed, 193/195 statements and 48/48 branches covered for the new accounting package (combined coverage rounds to 99%). Synthetic demo passed: $10,000 initial equity, $9,996 after opening 25 long A and 25 short B at $100 each with $2 per fill, $10,371 at marks A=$110/B=$95, $10,367 after closing; gross realized P&L $375, cumulative fees $8, net P&L $367. No real data used. Full repository, Python 3.12, Ruff, Mypy, and GitHub CI not verified in the assistant environment.
- Local verification: extract ZIP at repository root, review files, run `uv run pytest tests/unit/test_positions.py tests/unit/test_portfolio.py -v`, `uv run python scripts/portfolio_demo.py`, and `./scripts/check.ps1` in PowerShell. Update README and mark Step 6 complete only after local verification and user confirmation. Review and commit in small groups: package marker/validation/models, position transitions + tests, portfolio ledger + tests, demo/methodology, then README/roadmap. Avoid `git add .` until all files are reviewed. Prefer a dedicated feature branch and keep CI check-only.

**Acceptance:** deterministic accounting examples reconcile to expected cash, positions and equity. Unsupported brokerage or margin behavior is clearly documented rather than implied.

Suggested commit: `feat: implement multi-asset portfolio accounting`

### Step 7 — Backtesting and execution engine

- [ ] Define a minimal strategy interface with clear input/output and position semantics.
- [ ] Process historical observations chronologically.
- [ ] Separate signal timestamps from fill timestamps; for the initial daily model, use an explicitly documented next-available-bar execution convention.
- [ ] Implement configurable commissions and slippage; model or explicitly disclose borrowing/financing assumptions for shorts.
- [ ] Support buy-and-hold and multi-asset long/short simulations.
- [ ] Record orders/trades, equity, exposure, turnover and costs.
- [ ] Test look-ahead prevention, execution timing, missing bars, costs and accounting consistency.
- [ ] Define how positions are valued when an instrument is closed or a bar is missing; do not simulate trades at nonexistent prices.

Implementation supplied as `phase0_step7.zip` (Step 7 treated as complete on 2026-12-16; original local verification results not supplied):

- New files: `src/quantlab/backtesting/{market,costs,execution,results,engine}.py`, `src/quantlab/strategies/{__init__,base}.py`, `tests/unit/{test_backtest_market,test_execution,test_backtest_engine}.py`, `scripts/backtest_demo.py`, `docs/backtesting.md`. No Step 6 ledger changes, new dependencies, lockfile changes, or CI workflow changes. The package uses the actual supplied Step 6 `Portfolio`, `Fill` and `PortfolioConstraintError`.
- `MarketBars(opens, closes)` requires complete same-session matrices with identical ordered symbols and session indices; positive finite prices, unique normalized symbols, timezone-naive sorted daily session labels. `MarketBars.from_market_data(data)` adapts Step 4 canonical data using reported `open`/`close`, explicit common currency and either equities/ETFs or crypto-only asset classes. Reject incomplete/asynchronous bars; no implicit intersection, forward filling, stale marks, or missing-price execution. Whole sessions omitted by all instruments cannot be detected; caller must ensure coverage and compatible market times. Mixed-market execution deferred.
- `Strategy.on_close(context)` receives only closing-price history through the current session, defensive position copy and current snapshot. Returns absolute signed quantities; missing symbol means target zero, `{}` means flatten, `None` means hold. Fresh strategy instance recommended for independent runs. Engine cannot prevent leakage through external data or pretrained models. History copying is intentionally simple but quadratic in history length.
- `BacktestEngine(initial_cash=10000, max_gross_leverage=1.0, costs=TradingCosts(...)).run(bars, strategy)` executes previous close targets at next supplied open, uses opening marks for capital checks and closing marks for daily valuation. Atomic batches, no partial fills/automatic retries/resizing, rejected batches journaled; final pending signal expires; open positions marked at final close, not forcibly closed. First session has no orders. Each run creates a fresh ledger.
- `TradingCosts(fixed_commission=0, commission_bps=0, slippage_bps=0)` uses adverse signed slippage and commission on absolute executed notional. Slippage already embedded in fills, not subtracted twice. `BacktestResult` contains dated `OrderBatch` and `EquityRecord` tuples; `equity_frame()` exports close history. Turnover = gross executed notional / positive pre-trade opening equity; undefined otherwise. Metrics and plotting deferred to Steps 8–9.
- Modeling limitations: common currency, price-only Yahoo OHLC basis (potentially split-adjusted; not original execution prices), no dividend/split event handling, borrow costs/availability, interest, FX, liquidity, market impact or brokerage liquidation. Shorting uses simplified Step 6 capital constraints. Atomic fills and daily openings are simulation assumptions. No live trading.
- Isolated verification on Linux Python 3.13.5, Pandas 2.2.3: 59 new tests passed; 203/203 statements and 56/56 branches across six new functional modules covered. Combined supplied Step 5/6/7 tests: 166 passed. Offline demo: buy-and-hold final equity $10,250; scheduled pair final equity $10,367 ($375 gross realized minus $8 fees). Full local checkout, Steps 1–4 tests, Python 3.12, strict Mypy/Ruff, build, live demonstration and CI remain unverified.
- Local verification: extract ZIP, run `uv run pytest tests/unit/test_backtest_market.py tests/unit/test_execution.py tests/unit/test_backtest_engine.py -v`, `uv run python scripts/backtest_demo.py`, and `./scripts/check.ps1`; optional `uv run python scripts/backtest_demo.py --live`. Review auto-fixes and update README using `docs/backtesting.md`. Commit in dependency order: market + tests; costs/execution + tests; strategy protocol; result records; engine + tests; demo; docs/README/ROADMAP. Mark Step 7 complete only after local verification and user confirmation.

**Acceptance:** a hand-calculated example and a synthetic long/short example produce expected trades and equity; signals cannot execute before their information is available. This initial engine need not support live trading, order books or market impact models.

Suggested commit: `feat: implement historical backtesting and execution engine`

### Step 8 — Performance and risk metrics

- [ ] Implement cumulative return, annualized return and annualized volatility.
- [ ] Implement Sharpe, Sortino and Calmar ratios with documented conventions.
- [ ] Implement maximum drawdown and drawdown series.
- [ ] Implement win rate, profit factor, number of trades and transaction costs where meaningful.
- [ ] Implement benchmark comparison and applicable beta, VaR and CVaR calculations.
- [ ] Support explicit annualization frequencies and risk-free-rate assumptions.
- [ ] Define behavior for no trades, zero variance, zero drawdown and insufficient observations.
- [ ] Compare results against deterministic examples.

Implementation supplied as `phase0_step8.zip` (Step 8 treated as complete on 2026-12-22; exact local verification not supplied):

- New files: `src/quantlab/metrics/{__init__,_validation,performance,risk,benchmark,trading,summary}.py`, `tests/unit/{test_performance_metrics,test_risk_metrics,test_benchmark_metrics,test_backtest_metrics}.py`, `scripts/metrics_demo.py`, and `docs/metrics.md`. No existing modules, dependencies, lockfile, or CI workflow changes. Uses the actual supplied Step 7 `BacktestResult` and Step 6 journal.
- `summarize_backtest(result, periods_per_year=252, annual_risk_free_rate=0.0, confidence=0.95, benchmark_equity=None)` returns an immutable `PerformanceSummary` with nested trading and optional benchmark metrics. `dataclasses.asdict` enables JSON serialization. No trades, downloads, plots, or report files are generated by the metrics package. Step 9 will handle artifact generation.
- Equity path starts at the first close, which equals initial cash under next-open execution. Periodic returns exclude a fictitious first interval; CAGR uses observed intervals (not elapsed calendar time); annualization factor is required. Volatility uses sample standard deviation, Sharpe arithmetic excess return and Sortino downside RMS across all periods, both with explicit effective annual risk-free assumption (default zero). Risk ratios require at least two returns; CAGR requires one. Undefined metrics return `None`. Nonpositive close equity triggers insolvency flag, suppresses CAGR and return-based risk metrics, but preserves total return, terminal P&L and drawdown. No silent imputation or date intersection.
- Drawdown series is nonpositive; maximum drawdown is a positive magnitude and can exceed 100% after insolvency. Calmar uses same-sample CAGR / maximum drawdown. Historical one-period loss VaR uses inverse empirical CDF; CVaR uses worst tail probability mass with fractional boundary weighting. Both use loss sign (negative possible for all gains). Short samples are inadequate for reliable tail inference or annualized performance.
- Benchmark comparison requires identical valuation dates, consistent execution/cost assumptions, price/dividend basis and currency. Excess total return is a percentage-point difference; alpha is the annualized arithmetic single-factor excess-return intercept and beta is covariance / benchmark variance. Undefined for zero benchmark variance, insufficient observations or strategy insolvency. No implicit benchmark acquisition.
- Trading metrics count accepted fills and closing-fill events (partial close, reversal or full closure), not whole round trips or pair-level trades. Breakeven closures count in win-rate denominator. Gross realized P&L uses execution prices, excluding commissions; profit factor undefined with no gross losses. Commission and slippage are separately tracked; slippage is already embedded in fills, commissions already deducted from equity. No double deduction. Cumulative turnover sums session ratios; undefined if any session ratio is undefined. Rejected and expired batches counted separately.
- Isolated Linux Python 3.13.5, Pandas 2.2.3, NumPy 2.3.5, Statsmodels 0.14.6: 55 new tests passed and 221 combined Step 5–8 tests passed; 252/253 metric-package statements and 58/60 branches covered (99% combined rounded). Actual supplied Step 5–7 archives used. Offline demo: pair final equity $10,367, gross realized $375, fees $8, net P&L $367; fixed-quantity baseline return 6.23%, pair return 3.67%. Only three return intervals; illustrative accounting check, not evidence of performance.
- Local verification: extract ZIP, run `uv run pytest tests/unit/test_performance_metrics.py tests/unit/test_risk_metrics.py tests/unit/test_benchmark_metrics.py tests/unit/test_backtest_metrics.py -v`, `uv run python scripts/metrics_demo.py`, and `./scripts/check.ps1`. Full local checkout, Steps 1–4 tests, Python 3.12, strict Mypy/Ruff, package build and CI remain unverified (Ruff/Mypy/PyArrow/yfinance unavailable in isolated environment). Update README from docs and roadmap only after local checks. Small commits: (1) package marker + validation + performance + tests; (2) risk + tests; (3) benchmark + tests; (4) trading + summary + integration tests; (5) demo; (6) docs/README/ROADMAP. Review explicit staged paths. No additional dependencies or data providers.

**Acceptance:** metrics are reproducible, use consistent units and conventions and do not silently produce misleading values for undefined cases. Prioritize core return/risk metrics before optional advanced metrics.

Suggested commit: `feat: add standardized performance and risk metrics`

### Step 9 — Visualization and reporting

- [ ] Generate equity curve and benchmark comparison plots.
- [ ] Generate drawdown, return distribution and trade/position plots.
- [ ] Export metrics and trades in machine-readable JSON/CSV formats.
- [ ] Store experiment parameters, data provenance and assumptions alongside results.
- [ ] Make output directories configurable and use a headless plotting backend in automated tests.
- [ ] Test that expected report artifacts are produced.

Implementation supplied as `phase0_step9.zip` (Step 9 treated as complete based on user progression on 2026-12-22; local verification results not supplied):

- Install the sole new runtime dependency with `uv add "matplotlib>=3.10,<3.11"` (tested 3.10.8). Let uv update the existing pyproject.toml and uv.lock; no existing core files or CI workflows require replacement. yfinance remains the only market data provider.
- New files: `src/quantlab/visualization/{__init__,exports,plots,reports}.py`, `tests/unit/{test_reports,test_report_plots}.py`, `scripts/report_demo.py`, and `docs/reporting.md`. The demo reuses the Step 8 synthetic schedule and fixed-quantity baseline. `generate_report(result, output_dir, metadata=ReportMetadata(...), periods_per_year=252, benchmark_equity=None, annual_risk_free_rate=0.0, confidence=0.95)` returns the Step 8 PerformanceSummary and writes nine files: metrics.json, metadata.json, equity.csv, trades.csv, positions.csv and four PNGs under figures (equity, drawdown, returns, positions).
- Equity plot indexes strategy and optional benchmark independently to 100; raw values preserved in CSV. Drawdowns remain nonpositive (including below -100%); charts use percentage formatting. Periodic simple returns exclude first close; suppress all return intervals and annotate the histogram if equity ever becomes nonpositive. One-session and no-fill cases produce explicit unavailable/empty chart states and stable CSV headers.
- Trades include accepted fills only in journal order, including actual signal and execution sessions, signed quantities, execution prices, fees, gross realized P&L and immediate ledger effects. Position histories use ledger quantity_after, carry unchanged holdings across sessions, zero flat, negative short; only traded symbols appear. Plot per-symbol signed quantities, with buy/sell markers on actual execution dates. No forward filling market prices, no signal-to-trade substitution, no double deduction of costs.
- ReportMetadata requires strategy name, parameters, nonempty data provenance and assumptions, and benchmark name iff benchmark equity supplied. Researcher must supply actual source/options/retrieval/checksum, strategy and cost/short/price assumptions, code version and benchmark construction as applicable; reporter cannot infer these. Records actual observed period, cash, annualization, risk-free rate, confidence, and Python/NumPy/Pandas/Matplotlib versions. Strict JSON uses null for undefined metrics, refuses nonfinite or unserializable metadata. Output path must be new to prevent overwrites; metadata is written last. I/O errors may leave partial files; no transactional guarantee. Figures use explicit FigureCanvasAgg, not global backend changes or GUI.
- Isolated Linux Python 3.12.16, Pandas 2.2.3, NumPy 2.3.5, Matplotlib 3.10.8: 22 new standard-library unittest cases passed against actual Step 6–8 code from supplied archives (including rejected/expired fills, reversals, data/plot contents, no trades, one session, insolvency, invalid metadata/benchmark, overwrite refusal and PNG decoding). Offline demo generated all nine files: initial USD 10,000, final USD 10,367, 3.67% cumulative return, 0% maximum drawdown, four fills, USD 8 commissions, baseline 6.23%. Three intervals: annualized/tail values are illustrative only. The full checkout, previous pytest suite, coverage, Ruff/Mypy, actual locked dependency resolution, Windows and GitHub Actions are unverified here (pytest/Ruff/Mypy unavailable).
- Local verification: run `uv add "matplotlib>=3.10,<3.11"`, extract ZIP at root, run `uv run pytest tests/unit/test_reports.py tests/unit/test_report_plots.py -v`, `uv run python scripts/report_demo.py --output-dir results/step9_demo` (fresh directory), inspect outputs and run `./scripts/check.ps1`. Update README as indicated in docs/reporting.md. Ensure generated root results/ outputs are ignored; avoid committing market data. Suggested review order: dependency/lock; visualization marker + exports + plots + plot tests; report orchestration + report tests; demo; docs/README/ROADMAP (+ ignore adjustment if needed). Mark complete only after user confirmation of local checks.

**Acceptance:** a sample run generates standardized reports without requiring an interactive display or manual editing.

- Follow-up on 2026-12-22: user showed strict Mypy errors for untyped Matplotlib AutoDateLocator and ConciseDateFormatter constructors. Suggested targeted `# type: ignore[no-untyped-call]` on the two constructor assignments in `_style`, preserving strict Mypy elsewhere. Rerun results were not supplied.

Suggested commit: `feat: generate reproducible backtest reports and plots`

### Step 10 — End-to-end validation and documentation

- [x] Run a complete offline synthetic-data pipeline from data normalization to report generation (isolated tests passed; local full suite output not supplied).
- [ ] Perform a manual historical-data smoke test for equities and crypto when connectivity permits.
- [x] Verify buy-and-hold and multi-asset long/short examples (isolated hand-checkable integration fixture passed).
- [ ] Review all CI checks and relevant coverage reports; target approximately 90% coverage for critical mathematical and accounting logic while prioritizing meaningful tests.
- [x] Document install, test, run and troubleshooting commands (provided in validation guide; clean-checkout verification still unreported).
- [x] Document data-source limitations, adjustment policy, calendars, backtesting assumptions and known risks.
- [ ] Verify a clean checkout is reproducible using locked dependencies.
- [x] Prepare updated root README and ROADMAP replacement files reflecting observed outcomes and pending evidence (installation/commit by user not yet verified).

Implementation supplied as `phase0_step10.zip` (Step 10 implementation complete, including the follow-up timestamp fix; final local acceptance evidence remains partly unreported):

- New files: `tests/integration/test_phase0_pipeline.py`, `scripts/phase0_live_smoke.py`, `docs/phase0_validation.md`, `docs/phase0_completion.md`, `docs/phase0_readme.md`. No new dependency, data provider, core-module replacement or CI change. Merge suggested README content into existing root README rather than overwriting the user's content; review ignore rules for root results and cache outputs. Keep lockfile unchanged.
- Eight standard-library unittest integration cases (discoverable via pytest) exercise actual canonical normalization, validation, Parquet write and verified cache hit, returns/correlation/lagged Z-score, MarketBars, next-open strategy decisions, portfolio accounting, benchmark/risk metrics, trade and position exports, and all nine report artifacts. Mock only provider-facing load_historical_data in the delivered tests. Check cache corruption fails closed, incomplete open/session bars fail, mixed equity/crypto calendars cannot be jointly backtested despite preserved research alignment, earlier decisions/fills are unchanged by future prices, and the live smoke script is tested with mocked separate histories and refuses network use without --live.
- Hand-checkable four-session synthetic fixture: initial USD 10,000, +25 A/-25 B entered Jan 3, exit Jan 6, fixed fee USD 2/fill, 100 bps adverse slippage. Strategy equity [10000, 9771, 10392, 10392], benchmark [10000, 9848, 10348, 10598]. Gross realized USD 400, fees USD 8, slippage USD 100 already included in fills, net P&L USD 392, four fills/two closing fills, strategy return 3.92%, maximum drawdown magnitude 2.29%, benchmark return 5.98%, excess -2.06 percentage points. The fixture deliberately tests accounting and timing, not a trading signal or market edge.
- Isolated Linux Python 3.12.16, Pandas 2.2.3, NumPy 2.3.5, PyArrow 25.0.1 and Matplotlib 3.10.8: 8 new integration tests passed; actual Parquet cache and PNG decoding verified; 22 prior Step 9 unittest cases also passed again. Actual Step 4–9 archive code was used, with isolated fail-closed import/request-validation stand-ins for unavailable Step 3 loader/exceptions and absent Statsmodels (ADF/cointegration not tested). These stand-ins are not distributed; delivered tests import the user's real Step 3 and Statsmodels package. The actual full repo, full pytest collection, Mypy/Ruff, coverage, live Yahoo retrieval, locked install, Windows, packaging and remote CI remain unverified here.
- Manual live smoke: `uv run --locked python scripts/phase0_live_smoke.py --live --output-dir results/phase0_live`. New directory per run; AAPL equity and BTC-USD crypto simulated independently with 252 and 365 annualization factors, same USD quote basis, request 2025-01-02 inclusive to 2025-02-01 exclusive by default. Each fresh cache + second cached read, one fixed target buy at next supplied open, actual manifest in metadata, nine report files and printed results. No exact expected P&L or session count; review returned observations and limitations. Network required; explicitly opt in; CI only runs deterministic mocked tests. Actual live run not executed here.
- Local verification: extract ZIP, `uv sync --locked`, `uv run --locked pytest tests/integration/test_phase0_pipeline.py -v`, `./scripts/check.ps1`, run manual historical smoke when available, review coverage and CI, merge README content and complete the evidence record. Commit changes and verify a separate local clean clone with `uv sync --locked --python 3.12`, package import, full pytest and `uv build`; do not delete the original environment. Record actual tests, coverage, command output, commit SHA, CI and observed live dates/results. An explicit recorded deferral for live retrieval is acceptable if the provider/network prevents it and the user approves; critical offline failure must be fixed before Project 01.

#### Follow-up — timestamp precision and final documentation (2026-12-23)

- The user's Windows historical smoke test reached the fresh/cache equality assertion but stopped because the fresh `timestamp` column was `datetime64[s]` and the restored Parquet column was `datetime64[ms]`. This identified a representation mismatch, not proof of mismatched date values or a successful full live run.
- Reviewed the user's uploaded `preprocessing.py`, `cache.py`, `test_phase0_pipeline.py` and `phase0_live_smoke.py`. Normalization now converts validated, timezone-naive midnight session labels to `datetime64[ns]`; cache reads validate the stored file and canonical data before converting timestamp precision to nanoseconds. Existing valid millisecond caches remain readable without a new download, and strict frame equality is preserved. No new dependency, provider, timestamp shifting, calendar filling or change in price semantics.
- The synthetic fixture now constructs a seconds-resolution DatetimeIndex using `.as_unit("s")` to reproduce the original failure. All eight delivered integration cases passed again in the isolated Python 3.12.16 / Pandas 2.2.3 / PyArrow 25.0.1 environment using the uploaded versions and previously reconstructed core. Independent strict round-trip checks for seconds, milliseconds, microseconds and nanoseconds all passed; an existing millisecond Parquet cache with a validated checksum was read and converted without a download. The earlier loader/Statsmodels stand-in limitations still apply; no real Yahoo request or user's full locked Windows suite was run here.
- Recommended an optional explicit assertion for canonical `datetime64[ns]` in the integration test; whether the user added it was not observed. The live smoke script requires no code change.
- Recommended `/results/` in the root .gitignore (preserving flexibility for project-level results). If generated results were already tracked, remove with `git rm -r --cached results/`. The user reported consolidating Step 10 and subsequent changes into one push; exact SHA and ignore-file contents were not supplied. Suggested commit message: `feat: complete core framework validation, testing, and documentation`.
- Replacement root README and ROADMAP prepared. The README is based on the known repository files and Step 10 README draft; the user's current local README is not available for comparison. No unverified coverage percentage, CI badge, license claim or remote URL is asserted.

**Acceptance:** implementation of all ten infrastructure steps is recorded. Final local-checkout acceptance is distinct: supply or record already-completed checks in `docs/phase0_completion.md`, including the successful live rerun (or explicitly accepted deferral), full quality checks, actual coverage, clean locked checkout and configured CI status. Do not claim success for an unreported check. Any critical offline failure must be fixed before proceeding to Project 01.

Suggested consolidated commit: `feat: complete core framework validation, testing, and documentation`

### Phase 0 acceptance checklist

The checklist tracks final local-checkout evidence, not whether code has been delivered. Isolated verification is documented above; unchecked items may already have been run locally, but their outcomes have not been supplied.

- [ ] Reproducible package installation from a clean checkout.
- [ ] Historical stock and cryptocurrency retrieval using `yfinance` only (manual live verification recorded separately from offline tests).
- [ ] Standardized, validated historical market data and local Parquet caching.
- [ ] Documented price adjustments, calendars, date boundaries and missing-data policy.
- [x] Tested returns, Z-scores, correlation and other initial statistical utilities (Step 5 user-confirmed; isolated tests recorded).
- [ ] Verified buy-and-hold and multi-asset long/short backtests.
- [ ] Verified cash, position and equity accounting with known test values.
- [ ] Explicit execution timing and costs; look-ahead prevention tested.
- [ ] Performance metrics and equity/drawdown plots generated automatically.
- [ ] Offline unit and integration tests pass; GitHub Actions status verified when available.
- [ ] Root README and methodology documentation describe actual behavior and limitations.
- [ ] Development log and next-step handoff updated.

## 6. Initial data universe and limitations

Use a small configurable universe during development rather than downloading thousands of tickers. The following are candidates for research, not trading recommendations.

| Category | Candidate tickers |
| --- | --- |
| Technology | AAPL, MSFT, NVDA, GOOGL, AMD |
| Financials | JPM, BAC, V, MA |
| Consumer goods | KO, PEP, PG |
| Energy | XOM, CVX |
| Equity ETFs | SPY, VOO, QQQ, IWM |
| Crypto | BTC-USD, ETH-USD, SOL-USD |
| Commodity ETFs | GLD, SLV |
| Fixed-income ETFs | TLT, BND |
| Market reference series | ^VIX, ^GSPC |

Data conventions and known limitations:

- Daily US equities use exchange sessions; crypto trades continuously. Use appropriate calendar alignment and explicit annualization (commonly 252 equity or 365 crypto daily periods, not a universal constant).
- Yahoo Finance indices are reference series, not necessarily directly tradable assets. ETFs may serve as tradable proxies when appropriate.
- Historical ticker availability varies. Do not assume every symbol has data for the full requested date range.
- `yfinance` is an unofficial client, not a guaranteed exchange-grade feed. Requests can fail or return incomplete/revised data. Record retrieval dates and assumptions, and inspect data quality.
- Do not infer executable cross-exchange arbitrage, order book state, funding rates or real-time fills from aggregate daily prices.
- Public source code and synthetic fixtures can be committed; do not redistribute third-party market data without checking applicable terms. Store downloaded data locally.
- A universe composed of current tickers can introduce survivorship bias. Document this limitation; do not claim point-in-time universe coverage without appropriate data.

Reference: [yfinance repository](https://github.com/ranaroussi/yfinance). No additional data provider is in the current scope.

## 7. Strategy project roadmap

The plan is to work through increasingly complex projects after Phase 0. Pairs Trading remains Project 01 by preference; the ordering thereafter prioritizes progressive learning. Project IDs below are a proposed long-term sequence, not a commitment to implement every item or introduce additional providers. Research time estimates for individual projects are intentionally deferred until scope and infrastructure are known.

### Level 1 — Fundamentals

| ID | Project folder | Learning objective |
| --- | --- | --- |
| 01 | `01_pairs_trading` | Correlation, cointegration, hedge ratios, spread Z-scores |
| 02 | `02_mean_reversion` | Rolling statistics and reversal signals |
| 03 | `03_momentum_trading` | Trend following |
| 04 | `04_time_series_momentum` | Multi-horizon individual asset momentum |
| 05 | `05_breakout_trading` | Historical range breakouts |
| 06 | `06_cross_sectional_momentum` | Relative asset ranking |
| 07 | `07_volatility_breakout` | Volatility compression and expansion |
| 08 | `08_kelly_criterion` | Position sizing and estimation uncertainty |
| 09 | `09_volatility_targeting` | Exposure management |
| 10 | `10_minimum_variance_portfolio` | Covariance-based allocation |

### Level 2 — Statistical modeling

| ID | Project folder | Learning objective |
| --- | --- | --- |
| 11 | `11_markowitz_optimization` | Efficient frontier |
| 12 | `12_risk_parity` | Equal risk contributions |
| 13 | `13_lead_lag_trading` | Cross-correlation and lagged signals |
| 14 | `14_factor_investing` | Price-derived factors and cross-sectional portfolios |
| 15 | `15_ornstein_uhlenbeck` | Stochastic mean reversion and half-life |
| 16 | `16_garch_volatility` | Conditional volatility forecasting |
| 17 | `17_hierarchical_risk_parity` | Clustering and portfolio allocation |
| 18 | `18_kalman_filter_pairs` | Time-varying hedge ratios |
| 19 | `19_basket_statistical_arbitrage` | Multi-asset equilibrium relationships |
| 20 | `20_pca_statistical_arbitrage` | Common factors and residual signals |

### Level 3 — Advanced modeling and arbitrage

| ID | Project folder | Learning objective | Data status |
| --- | --- | --- | --- |
| 21 | `21_market_regime_detection` | HMMs and clustering | Daily research feasible |
| 22 | `22_regime_based_trading` | Conditional strategy selection | Daily research feasible |
| 23 | `23_black_litterman` | Market equilibrium and investor views | Assumptions/inputs needed |
| 24 | `24_cvar_optimization` | Tail-risk optimization | Daily research feasible |
| 25 | `25_cross_exchange_arbitrage` | Venue-specific pricing | Deferred |
| 26 | `26_triangular_arbitrage` | Executable conversion cycles | Deferred |
| 27 | `27_funding_rate_arbitrage` | Perpetual futures funding | Deferred |
| 28 | `28_cash_and_carry_arbitrage` | Spot/futures basis and financing | Deferred for realistic crypto execution |
| 29 | `29_dynamic_hedging` | Exposure reduction | Daily research feasible for simple hedges |
| 30 | `30_robust_portfolio_optimization` | Uncertain returns and covariance estimates | Daily research feasible |

### Level 4 — Machine learning and market microstructure

| ID | Project folder | Learning objective | Data status |
| --- | --- | --- | --- |
| 31 | `31_ml_direction_prediction` | Classification | Daily research feasible |
| 32 | `32_ml_return_prediction` | Regression | Daily research feasible |
| 33 | `33_market_anomaly_detection` | Unsupervised anomaly detection | Daily research feasible |
| 34 | `34_ensemble_trading` | Combining predictions | Daily research feasible |
| 35 | `35_order_book_imbalance` | Limit order book features | Deferred |
| 36 | `36_order_flow_trading` | Trade-level execution data | Deferred |
| 37 | `37_sentiment_trading` | Time-aligned external text signals | Deferred |
| 38 | `38_deep_time_series_forecasting` | LSTM, GRU, TCN comparisons | Daily research feasible |
| 39 | `39_nonlinear_statistical_arbitrage` | Kernel and neural spread models | Daily research feasible |
| 40 | `40_market_making` | Bid/ask placement and inventory | Deferred for empirical execution research |

### Level 5 — Deep learning and reinforcement learning

| ID | Project folder | Learning objective | Data status |
| --- | --- | --- | --- |
| 41 | `41_transformer_trading` | Multivariate temporal modeling | Daily research feasible |
| 42 | `42_rl_single_asset_trading` | Sequential buy/sell/hold policies | Daily simulation feasible |
| 43 | `43_rl_position_sizing` | Continuous sizing decisions | Daily simulation feasible |
| 44 | `44_graph_neural_network_trading` | Cross-asset graph relationships | Daily research feasible |
| 45 | `45_rl_statistical_arbitrage` | Learning spread entry and exit policies | Daily simulation feasible |
| 46 | `46_rl_portfolio_allocation` | Dynamic multi-asset allocations | Daily simulation feasible |
| 47 | `47_adaptive_strategy_selection` | Bandits/RL strategy switching | Daily simulation feasible |
| 48 | `48_rl_optimal_execution` | Execution costs and market impact | Deferred for empirical execution research |
| 49 | `49_rl_market_making` | Inventory-aware quoting policies | Deferred for empirical execution research |
| 50 | `50_multi_agent_trading` | Interacting learning agents | Synthetic simulation possible; realistic validation deferred |

Deferred projects can be skipped without changing their IDs. They remain future ideas, not permission to introduce additional data providers. Synthetic simulations may teach mechanics, but must not be represented as validated historical trading performance. Daily-data feasibility does not imply sufficient sample size, a reliable predictive edge or profitability.

## 8. Project 01 — Pairs Trading

**Status:** Next project — planned, not implemented. The shared core implementation is complete; begin Project 01 once final local acceptance is confirmed or recorded deferrals are explicitly agreed. Do not repeat completed core development.

**Research question:** Do statistically selected asset pairs exhibit sufficiently stable mean reversion to produce out-of-sample simulated returns after costs?

Initial implementation scope:

1. Retrieve aligned historical prices using the core loader.
2. Screen candidate pairs with correlation of returns.
3. Test candidate price relationships for cointegration using training data only; correlation alone does not establish cointegration.
4. Estimate a hedge ratio and construct a spread (e.g., regression residual).
5. Calculate rolling spread Z-scores using available historical observations.
6. Generate long/short spread positions with configurable entry, exit and stop thresholds.
7. Backtest with explicit fill timing, hedge-ratio-aware sizing, fees, slippage and short-cost assumptions.
8. Evaluate on unseen data against appropriate passive/cash benchmarks and report both successful and unsuccessful pairs.

Illustrative initial parameters for experimentation (not optimized or proven): entry at Z-score ±2, exit near zero, stop near absolute Z-score 4. Fit thresholds and hedge parameters only on permitted historical data; do not select parameters based on final test performance.

Candidate pairs: KO/PEP, V/MA, XOM/CVX, JPM/BAC, SPY/VOO and BTC-USD/ETH-USD. These are hypotheses to investigate, not verified cointegrated or profitable pairs.

Possible reports: correlation heatmap, spread and Z-score plots, positions, trades, equity curve, benchmark, drawdown and summary metrics. Discuss instability, multiple testing, pair-selection bias, trading costs and shorting limitations.

## 9. Individual project conventions

Use a consistent folder pattern, scaled to complexity:

```text
projects/01_pairs_trading/
├── README.md
├── config.yaml
├── main.py
├── src/
│   ├── strategy.py
│   └── analysis.py
├── notebooks/
│   └── exploration.ipynb
├── tests/
│   └── test_strategy.py
└── results/
    ├── metrics.json
    ├── trades.csv
    └── figures/
```

The project README must state the question, theory, data, assumptions, reproduction commands, evaluation protocol, findings and limitations. Small projects can use fewer files. Results may be stored locally; only commit appropriate permitted outputs and avoid committing raw third-party data.

### Definition of completion for a strategy project

- [ ] Explain the mathematical theory and research hypothesis.
- [ ] Use the shared core to obtain and validate data.
- [ ] Implement a configurable strategy and relevant tests.
- [ ] Include a meaningful baseline with comparable constraints.
- [ ] Separate training/validation/test chronologically; use walk-forward evaluation when suitable.
- [ ] Avoid leakage, look-ahead, unrealistic fills and unreported costs.
- [ ] Generate standardized metrics and visualizations where applicable.
- [ ] Record experiment configuration, data provenance and reproducibility instructions.
- [ ] Discuss risks, negative results, limitations and potential improvements.
- [ ] Run all relevant checks, update documentation and commit the project.

## 10. Engineering and research standards

### Local quality checks

The following are the Step 2 command conventions (completion user-confirmed; exact outputs not independently inspected). The local `scripts/check.ps1` applies safe Ruff fixes and formatting before final verification; CI is check-only. The source-only Mypy scope and package-only coverage scope are intentional for the initial setup.

```bash
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src
uv run --locked pytest --cov=quantlab --cov-report=term-missing --cov-report=html --cov-report=xml
uv build
```

CI should use locked dependencies, run applicable quality checks and produce a coverage report. Build/install verification can be added once packaging is configured. Keep live data smoke tests optional and separate. Add tests for every new core behavior, especially deterministic financial accounting and edge cases. Coverage is a diagnostic, not a substitute for correctness.

### Backtesting integrity

- No look-ahead bias: signals, feature transformations, pair selection, model fitting and tuning may only use data available at their simulated decision time.
- No data leakage: use chronological splits and keep the final test set untouched during development decisions.
- No false precision: account for fees, slippage, liquidity constraints and short-financing assumptions as appropriate; identify what is not modeled.
- Use explicit position semantics, execution timing, calendar, currency, corporate action and annualization conventions.
- Maintain comparable benchmarks, costs and capital constraints across comparable experiments.
- Report unsuccessful experiments and avoid equating historical profitability with future returns.
- Seed stochastic experiments where possible and record versions, parameters, data retrieval dates and evaluation periods.

## 11. Long-term phases

| Phase | Deliverable | Status |
| --- | --- | --- |
| 0 | Core infrastructure | Implementation complete (10/10); final local acceptance evidence partly pending |
| 1 | Traditional statistical trading projects | Next — begin with Project 01 after final infrastructure acceptance |
| 2 | Advanced statistical and stochastic models | Planned |
| 3 | Portfolio optimization and arbitrage | Planned; some methods deferred for data limitations |
| 4 | Machine learning trading strategies | Planned |
| 5 | Deep learning and reinforcement learning | Planned |
| 6 | Optional GitHub Pages research dashboard | Planned |

The numbered levels in the strategy catalog describe approximate difficulty; the phases are broader milestones and need not match levels exactly. Build the core incrementally as projects expose new needs. Do not build the dashboard, live execution infrastructure or deferred strategies ahead of the tested research foundation.

## 12. Development log and handoff

### Current checkpoint

- **Last delivered step:** Phase 0, Step 10 — End-to-end validation and documentation, including reviewed timestamp precision fixes and final replacement root documentation. All ten implementation steps delivered; exact local acceptance results remain partly unreported.
- **Current phase:** Transition from completed core implementation to Phase 1 — Traditional statistical trading projects.
- **Next action:** Replace root README and ROADMAP with the final copies. Confirm or record the outstanding acceptance evidence (do not rerun checks already completed successfully unless needed); use `uv run --locked python scripts/phase0_live_smoke.py --live --output-dir results/phase0_live_02` or another fresh path if the prior live run failed. Once critical offline checks and other acceptance criteria are satisfied or explicitly deferred where permitted, start Project 01 — Pairs Trading. Begin with a project-specific research question, causal training/validation/test design, configuration and tests; reuse existing core modules instead of building another backtester.
- **Repository state:** Windows local checkout, branch `main` observed earlier; `quantlab` editable installation and package build successful in Step 1. User reported Step 10 work and subsequent fixes consolidated into one push. Exact remote URL, latest commit SHA, current working-tree state, and actual remote CI outcome not supplied.
- **Tests / CI:** Steps 2 and 3 complete per user confirmation; Step 4 treated as complete based on progression. Step 5 complete per user confirmation; isolated tests: 42 passed, ~95% statement coverage on statistics only. Step 6 treated as complete based on progression; isolated tests: 65 passed, 193/195 statements and 48/48 branches covered. Step 7 isolated tests: 59 passed, 203/203 statements and 56/56 branches covered for six new modules; 166 combined Step 5–7 tests passed. Step 8 isolated tests: 55 new and 221 combined Step 5–8 passed; metric package 252/253 statements and 58/60 branches covered. Step 9 isolated tests: 22 new unittest cases passed under Python 3.12.16 with actual Step 6–8 code; all nine demo artifacts generated, PNGs decoded, plot content checked. Step 10 isolated tests: 8 integration cases passed with actual Step 4–9 archive implementations, real PyArrow and Matplotlib, mocked loader and import/request-validation stand-ins for missing Step 3 files and Statsmodels. The live smoke implementation was exercised with mocked data here; the user attempted a live run and observed the timestamp dtype mismatch. After reviewing the user's fix, all 8 integration cases and four timestamp precision round trips plus a legacy millisecond cache read passed in isolation. The user's successful live rerun, full local and CI results were not supplied. Planned configuration: Pytest discovery in `tests` and `projects`, Ruff lint/format, strict Mypy scoped to `src`, branch coverage of `quantlab`, and a Windows/Linux GitHub Actions matrix. Local check script auto-fixes safe Ruff issues; CI is check-only. Exact test counts, coverage, remote CI result and commit hash not supplied. No coverage threshold yet.
- **Known blockers:** Earlier PATH and import issues resolved. Optional environment deletion initially failed due to an access-denied error; user subsequently confirmed Step 1 complete, but final clean-environment output was not shown. No known active blocker in the user’s repository. Step 4 local verification results not supplied. Step 5 completion confirmed, but exact local verification outputs not supplied. Step 6 local results not supplied. Step 7 local verification not supplied; Step 8 local verification not supplied. Step 9 isolated tests passed; reported Mypy errors received targeted constructor fixes but exact rerun results were not supplied. Step 10 isolated integration tests and timestamp regression checks passed; the user's live smoke previously failed with a dtype mismatch and the reviewed fix passed isolated verification. Successful live rerun, full repository checks, actual pytest execution, coverage, strict Mypy/Ruff, locked install, packaging, clean checkout and remote CI remain unreported. Actual Step 3 source and Statsmodels were unavailable in the isolated environment. Exact license text not inspected.
- **Data source:** `yfinance` only. Do not add CoinGecko, Alpaca, CCXT or any other provider unless the scope is explicitly changed later.
- **User workflow:** Work through one development step at a time, explain what is being built and why, test before progressing, suggest a descriptive Git commit, and update this file after verified milestones.

### History

| Date | Phase / step | Outcome | Verification / commit |
| --- | --- | --- | --- |
| 2026-11-24 | Planning | Agreed on a reusable, tested, yfinance-only quantitative research repository; defined Phase 0 and selected Pairs Trading as the first project. | Planning document only; no implementation verified. |
| 2026-11-24 | Phase 0, Step 1 | Completed repository initialization and Python packaging, per user confirmation. Added minimal `quantlab` package, `pyproject.toml`, lockfile and initial documentation. `.gitattributes` and missing `.gitkeep` files were recommended during final review. | Terminal evidence: Python 3.12.9; editable installation; successful import from local source; built `.tar.gz` and `.whl`. Final clean recreation and commit hash not separately shown. |
| 2026-11-24 | Phase 0, Step 2 | User confirmed completion of testing and CI setup. Local check script upgraded to automatically apply safe Ruff fixes and formatting, then verify; CI remains check-only. | User-confirmed completion; exact test counts, coverage, remote CI results and commit hash not independently inspected. |
| 2026-11-24 | Phase 0, Step 3 | Started historical market data collection. Planned yfinance-only daily loader, explicit adjustment and date semantics, response normalization, errors, mocked tests and manual demo. | Implementation and checks pending at that time. |
| 2026-11-25 | Phase 0, Step 3 | User confirmed completion of historical market data collection. | User-confirmed; local tests, coverage, live demo, CI and commit hash not independently inspected. |
| 2026-11-25 | Phase 0, Step 4 | Started validation, canonical schema, explicit alignment and request-addressed Parquet cache; supplied implementation and offline tests. | 15 non-Parquet cases passed with isolated loader stand-ins; 8 Parquet cases, full repo quality checks and actual CI pending. |
| 2026-11-30 | Phase 0, Step 4 | User indicated readiness for Step 5; Step 4 treated as complete. | Individual local results, CI and commit hash not supplied. |
| 2026-11-30 | Phase 0, Step 5 | Supplied statistics package, offline tests, synthetic/live demo and methodology notes. | 42 isolated tests passed; 144/151 statements covered; synthetic demo passed. Full local quality checks and CI pending at time of delivery. |
| 2026-12-01 | Phase 0, Step 5 | User confirmed completion and readiness for Step 6. User prefers small reviewable commits staged with explicit paths. | Exact local test results, coverage, CI and commit hashes not supplied. |
| 2026-12-01 | Phase 0, Step 6 | Supplied single-currency average-cost portfolio ledger, immutable models, position transitions, capital limits, atomic batches, tests, synthetic demo and methodology. | 65 isolated tests passed; 193/195 statements and 48/48 branches covered; demo final equity $10,367. Local Python 3.12, full quality pipeline and CI pending. |

| 2026-12-09 | Phase 0, Step 6 | User indicated readiness to implement Step 7; Step 6 treated as complete. | Exact local verification and commit hashes not supplied. |
| 2026-12-09 | Phase 0, Step 7 | Supplied next-open backtesting engine, strict synchronized market bars, signed target strategy protocol, execution costs, dated records, tests and offline demo. | 59 new tests passed; 203/203 statements and 56/56 branches covered; 166 combined Step 5–7 tests passed; both synthetic demos reconciled. Local full pipeline and CI pending. |
| 2026-12-16 | Phase 0, Step 7 | User indicated readiness for Step 8; Step 7 treated as complete. | Exact local verification and commit hashes not supplied. |
| 2026-12-16 | Phase 0, Step 8 | Supplied performance, risk, benchmark and closing-fill metrics, structured summary, tests, demo and methodology. | 55 new tests and 221 combined Step 5–8 tests passed; 252/253 statements and 58/60 branches covered for new metrics package. Offline demo reconciled. Local checks and CI pending. |
| 2026-12-22 | Phase 0, Step 8 | User indicated readiness for Step 9; Step 8 treated as complete. | Exact local verification and commit hashes not supplied. |
| 2026-12-22 | Phase 0, Step 9 | Supplied reusable headless reporting, metadata, journal and position exports, four chart types, tests, offline demo and documentation. | 22 isolated unittest cases passed on Python 3.12.16; nine artifacts produced; local full checks and CI pending. |
| 2026-12-22 | Phase 0, Step 9 | User reported two strict Mypy errors in Matplotlib date formatting; targeted no-untyped-call ignores suggested. User indicated readiness for Step 10; Step 9 treated as complete. | Rerun/local/CI results not supplied. |
| 2026-12-22 | Phase 0, Step 10 | Supplied integration suite, explicit network-opt-in historical smoke command, validation/methodology guide, completion record and README merge guidance. | 8 isolated integration tests passed; real Parquet and nine report artifacts checked, live script exercised using mocked responses. Full local verification and CI pending. |
| 2026-12-23 | Phase 0, Step 10 follow-up | User reported fresh seconds-resolution versus cached milliseconds-resolution timestamp mismatch in the historical smoke test. Reviewed uploaded fix in preprocessing, cache and fixture; strict equality retained. | Eight integration cases passed after the fix; s/ms/us/ns round trips and legacy ms cache read passed in isolated environment. Actual live rerun and all local quality checks not supplied. |
| 2026-12-23 | Core implementation handoff | User consolidated Step 10 work and subsequent fixes into one push; recommended root results exclusion and a descriptive consolidated commit. Prepared updated root README and roadmap. | 10/10 implementation steps delivered; exact SHA, installation of docs, ignore-file contents, clean clone, live rerun, coverage and CI unreported. Project 01 is next after acceptance. |

### How to update this file

After each completed step or significant change:

1. Update the top status table and last-updated date.
2. Check off only verified tasks and acceptance criteria; change the step status accordingly.
3. Record implemented files, commands run, actual test/coverage/CI results and any commit hash available.
4. Add a dated development log entry; record deviations and reasons rather than silently changing the plan.
5. Update the current checkpoint with the exact next action, blockers and pending decisions.
6. Keep the roadmap in Git so changes to the project plan are versioned alongside implementation.

Suggested log entry template:

```markdown
### YYYY-MM-DD — Phase X, Step Y

- Status:
- Implemented:
- Files added/changed:
- Verification commands and actual results:
- Git commit (if available):
- Decisions or deviations:
- Known limitations / blockers:
- Next action:
```

### Resume prompt for a new conversation

Upload the latest `ROADMAP.md` to the new chat (and share the current repository files or accessible repository when relevant), then use this prompt:

> We are continuing my Quantitative Trading Lab repository. Read the attached ROADMAP.md in full and use it as the source of truth for the project scope, architecture, development standards, progress and next action. We are using Python 3.12 and yfinance as the only market data provider. We are building a reusable tested core before implementing individual quantitative finance projects, beginning with Pairs Trading. Inspect the available repository state and reconcile it with the roadmap before making changes. Continue from the current checkpoint, not from the beginning, and work on one step at a time. Explain the purpose, provide concrete implementation instructions or code, include automated tests, and specify how to verify the step. Do not claim tests, commits or CI succeeded unless actually verified. Do not expand the scope or add other data providers without my approval. When I confirm the step is complete, update the roadmap with verified progress, results, decisions and the next action, and suggest an appropriate Git commit message.

---

**Next milestone: Project 01 — Pairs Trading. The ten core implementation steps are complete; confirm/record remaining local acceptance evidence and any permitted explicit deferrals before implementation.**
