# Phase 0 — End-to-end validation and methodology

## Scope and purpose

The core is an educational, daily historical-research framework, not a
brokerage simulator or an automated real-money trading service. Phase 0
establishes reusable infrastructure. Real strategies begin in Project 01
(pairs trading).

This milestone adds integration tests, a separate manual historical-data
smoke test, and the final validation process. It introduces no new
runtime dependencies, data providers, or strategy implementations, and
does not replace the engine or existing unit tests.

## 1. Architecture

```mermaid
flowchart TD
    A["Yahoo Finance: daily bars"] --> B["data.loader"]
    B --> C["data.preprocessing / validation"]
    C --> D["data.cache: Parquet + manifest"]
    D --> E["MarketBars: compatible sessions"]
    E --> F["BacktestEngine"]
    F --> G["StrategyContext: past and current closes"]
    G --> H["Signed target quantities"]
    H --> F
    F --> I["Next-open fills / portfolio accounting"]
    I --> J["BacktestResult: equity and journal"]
    J --> K["PerformanceSummary"]
    J --> L["Trade and position exports"]
    K --> M["Report generator"]
    L --> M
    N["Experiment metadata"] --> M
    D --> O["Statistical research utilities"]
    O -. "Causal features selected by strategy" .-> G
```

The cache calls the normalizer on a miss. The engine is intentionally
independent of the provider, and the reporting layer has no network
dependency. The dotted relationship indicates a research capability, not
an engine-managed feature store: future strategies must compute features
using only their available information.

## 2. Setup and test on the existing checkout

Use Python 3.12 and uv from the repository root. The existing lockfile
contains the dependencies installed throughout Steps 1–9. Do not generate
a new project or replace the lockfile in this step.

```powershell
uv sync --locked
uv run --locked python --version
uv run --locked pytest tests/integration/test_phase0_pipeline.py -v
```

The new integration suite uses standard-library unittest cases, which
pytest discovers. It patches the data loader at the cache boundary with
synthetic provider-shaped DataFrames. The actual canonical normalizer,
validation, Parquet writer/reader, statistics utilities, engine,
accounting, metrics, and report code run. The smoke script is also
exercised with mocked responses, not by contacting Yahoo. Existing
loader tests remain responsible for testing the Step 3 response-format
handling.

The tests include:

- Cache miss, order-independent cache hit, SHA-256 manifest, and identical
  reconstructed canonical data.
- Reported OHLC versus separately supplied adjusted close; simple
  returns and causal trailing Z-scores.
- Fixed-quantity buy-and-hold and scheduled long/short under commissions
  and adverse slippage, including accounting identities.
- Exact next-open execution dates, no look-ahead in supplied history,
  identical earlier decisions/fills when future data changes.
- Equity, metrics, position and trade export contents; all four PNGs
  decode successfully.
- Rejection of corrupt cache, missing execution bars and incompatible
  calendars.
- Mocked stock/crypto smoke-script runs and explicit network opt-in.

### Hand-checkable integration example

Synthetic, four business sessions; USD, initial cash 10,000, fixed fee
2 per fill, adverse slippage 100 bps (1%) per fill. The relatively high
slippage is intentionally chosen to test the accounting identities,
not a claim about real-world transaction costs.

| Execution session | Asset | Signed quantity | Reference open | Executed price | Fee |
| --- | --- | ---: | ---: | ---: | ---: |
| Jan 3 | A | +25 | 100 | 101 | 2 |
| Jan 3 | B | -25 | 100 | 99 | 2 |
| Jan 6 | A | -25 | 110 | 108.90 | 2 |
| Jan 6 | B | +25 | 90 | 90.90 | 2 |

The first signal is issued on Jan 2 and executes Jan 3. The exit signal
is issued on Jan 3 and executes Jan 6. The Jan 3 closing marks are
A=95 and B=102, producing an unrealized loss of 225 and cumulative
commissions of 4. Jan 3 cash is 9,946 and signed holdings value is
-175, so equity is 9,771. At exit, gross realized P&L at execution
prices is 400; net P&L is 400 - 8 = 392. Slippage of 100 is already
included in execution prices and is not deducted again.

| Session | Strategy equity | Buy-and-hold equity |
| --- | ---: | ---: |
| 2025-01-02 | 10,000 | 10,000 |
| 2025-01-03 | 9,771 | 9,848 |
| 2025-01-06 | 10,392 | 10,348 |
| 2025-01-07 | 10,392 | 10,598 |

Final strategy return = 3.92%; maximum drawdown = 2.29% (magnitude);
baseline return = 5.98%; excess = -2.06 percentage points. Four fills,
two closing fills, fees 8, adverse slippage 100, total execution
cost 108. There are only three close-to-close intervals: annualized
and tail metrics are illustrative, not evidence of a trading edge.

To see a persistent offline report rather than temporary files in
tests, reuse Step 9's demo (different synthetic fixture and costs):

```powershell
uv run --locked python scripts/report_demo.py --output-dir results/phase0_offline_demo
```

## 3. Manual historical-data smoke test (network required)

Run only when internet access to Yahoo Finance is available:

```powershell
uv run --locked python scripts/phase0_live_smoke.py --live --output-dir results/phase0_live
```

The command deliberately requires `--live`. It downloads a small
historical period (2025-01-02 inclusive, 2025-02-01 exclusive), uses
a fresh cache directory for each instrument, verifies a second cached
read, builds MarketBars, runs a small fixed-quantity buy-and-hold and
generates a report. The two runs use AAPL (252 annualization periods)
and BTC-USD (365 annualization periods) separately, both USD. They are
connectivity and integration checks, not investment recommendations.

```text
results/phase0_live/
├── equity/
│   ├── cache/
│   └── report/
└── crypto/
    ├── cache/
    └── report/
```

Each report contains nine files from Step 9; each cache contains the
request-addressed Parquet file and JSON manifest, including recorded
retrieval time and checksum. Expected success means both instruments
return at least two valid sessions, cache round-trip matches, the
single entry is accepted at next observed open, each report contains
one fill, and the console prints both symbols and final completion.
There is no expected historical P&L value or exact session count
because the provider may revise observations or omit sessions.

Review observed timestamps and the manifest/request dates yourself.
The framework detects missing bars for a supplied synchronized session,
not entire missing sessions across all instruments. Single-instrument
runs cannot detect gaps in a provider's calendar without independent
calendar information. A smoke test is not a completeness audit.

Use a new output directory on every run, e.g. `results/phase0_live_02`.
If the provider fails, preserve the error and record it as blocked;
do not substitute another provider, fabricate prices, or interpret a
cached-only run as proof of live connectivity. The command is excluded
from CI. The integration suite uses mocked data instead.

## 4. Full quality checks and coverage

```powershell
./scripts/check.ps1
```

This invokes the existing local checks, including safe Ruff corrections.
Review any modified files before committing them. If running the individual
checks instead of the convenience script:

```powershell
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src
uv run --locked pytest --cov=quantlab --cov-report=term-missing --cov-report=html --cov-report=xml
uv build
```

Verify that pytest discovered the new integration file as well as existing
unit tests. Review the package and module counts in the terminal coverage
report; open the generated HTML report when useful. Review the
statistics and accounting modules first (aim for roughly 90% or higher
where meaningful); do not hard-code a threshold or weaken checking to
claim completion. Add regression tests for genuine uncovered risks.

If mypy reports the known Matplotlib `no-untyped-call` errors in
`_style`, preserve the targeted constructor annotations from Step 9:
`locator = AutoDateLocator()  # type: ignore[no-untyped-call]` and
`formatter = ConciseDateFormatter(locator)  # type: ignore[no-untyped-call]`.
Do not disable strict mypy globally. Verify the current code with the
actual lockfile; remove obsolete ignores if later versions provide types
and mypy reports them unused.

## 5. Clean-checkout verification

Review and commit the integration tests, script, documentation,
README changes and roadmap first. Do not commit generated reports,
downloaded data, local virtual environments, coverage output or build
products. Verify the root ignore patterns include `/results/` and
`/data/cache/` where relevant; preserve existing ignore rules.

In a PowerShell terminal at the original repo root, once the intended
changes are committed and status is clean:

```powershell
git status --short
git rev-parse HEAD
git clone --local . ../quantitative-trading-lab-clean-check
Set-Location ../quantitative-trading-lab-clean-check
uv sync --locked --python 3.12
uv run --locked python -c "import quantlab; print(quantlab.__file__)"
uv run --locked pytest
uv build
git status --short
```

Use an unused destination path. This creates a separate local clone of
the committed branch without deleting the original environment. The
lockfile must remain unchanged, the import should point at the clean
checkout, and tests and both package distributions should succeed.
Installing locked third-party packages may require network access.
If any command fails, record the failure and fix it rather than
declaring the clean checkout verified. Do not commit generated artifacts
in the clean clone. Return to the original repo before further work.

Push the reviewed commits normally. Verify the existing GitHub Actions
workflow succeeded on the relevant commit (including its configured
matrix jobs). Do not change CI simply to get a green status. Record the
commit SHA, workflow run/result and actual test/coverage numbers in
the completion record and roadmap.

## 6. Modeling conventions and limitations

| Area | Current model |
| --- | --- |
| Provider | Yahoo Finance through yfinance only; not a guaranteed or exchange-grade feed. |
| Frequency | Daily bars. Inclusive start, exclusive requested end. |
| Price adjustment | auto_adjust=False, actions=False. Yahoo-reported OHLC used for simulation; separately reported Adj Close for optional statistical research; do not use adjusted close as a fill price. Yahoo OHLC may already reflect split adjustments, not original historical execution prices. |
| Currency | Explicit common quote currency; no FX conversion. |
| Sessions | Timezone-naive midnight session labels. Observed intersections/unions for analysis; no market-price forward fill. Execution requires complete synchronized bars and compatible asset classes. Equity/ETF and crypto portfolios remain separate. |
| Information | Strategy receives only closes observed through the signal session, plus current positions/portfolio. External data, parameter fitting, feature transformations, and research splits remain the researcher's responsibility. |
| Execution | Close signal, next supplied open, signed target quantities, atomic fill batches. Rejections do not mutate accounts; final unexecuted signal expires. No forced exit at final close. |
| Costs | Fixed fee, commission bps and adverse slippage bps. Slippage is embedded in trade prices; fees are expensed immediately. Do not deduct either again from equity. |
| Shorts/margin | Simplified marked liability, available cash and gross leverage limits; no borrow availability, borrow costs, interest, broker liquidation or realistic margin rules. |
| Corporate actions | No dividend, split or other event-level accounting. Avoid interpreting price-only results as total-return portfolios. |
| Liquidity | No partial fills, spread modeling beyond simple slippage, order-book depth, market impact or capacity modeling. |
| Metrics | Decimal returns, session-count annualization (explicit 252/365 examples), sample volatility, nonnegative maximum drawdown magnitude, historical VaR/CVaR. Undefined JSON values are null. Nonpositive equity suppresses compounded/return-based risk metrics. |
| Benchmark | Same session index and comparable costs/currency/price basis. Chart paths are independently rebased to 100; CSV retains raw equity. |
| Reproducibility | Commit lockfile and code; record dates, parameter/seed choices, source, cache request and checksum, and assumptions. Cache snapshots are not point-in-time databases. |
| Research validity | Chronological train/validation/test splits; no tuning on the final test set; document selection, survivorship and multiple-testing bias. Report unsuccessful experiments too. |

A complete offline simulation and a successful small historical smoke
test demonstrate software connectivity and arithmetic, not market
coverage, scientific validity, expected profitability or readiness to
trade real money.

## 7. Completion checklist

Use `docs/phase0_completion.md` to capture results. Merge the
suggested README content from `docs/phase0_readme.md` into your existing
root README; keep information already present that is still accurate.
Update the root ROADMAP.md to reflect verified outcomes, rather than
copying illustrative test counts.

Phase 0 is done only after the offline suite, quality checks, clean
checkout and CI are verified, the documentation is updated, and live
retrieval either succeeds or its deferral is explicitly recorded and
accepted. Any failure in the critical offline path must be fixed before
Project 01.
