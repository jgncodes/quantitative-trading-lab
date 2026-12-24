# Quantitative Trading Lab

Quantitative Trading Lab is a Python 3.12 research framework for developing, backtesting, and evaluating quantitative trading strategies using daily historical stock, ETF, and cryptocurrency data from Yahoo Finance. The shared `quantlab` package integrates data acquisition and caching, statistical analysis, portfolio accounting, next-open execution simulation, risk metrics, and reproducible research reports.

The goal is to investigate how quantitative strategies work, measure their performance under explicit assumptions, and understand why they fail as well as why they succeed. This repository is for historical research and learning, not automated real-money execution.

## Features and research capabilities

| Component | Capabilities |
| --- | --- |
| Market data | Daily historical equities, ETFs, and cryptocurrency observations through `yfinance`; validated OHLC and separate adjusted-close fields |
| Data engineering | Canonical long-form schema, normalized daily timestamps, explicit calendar alignment, request-addressed Parquet cache and SHA-256 integrity checks |
| Statistics | Simple/log returns, rolling mean and volatility, Z-scores, correlation, covariance, ADF and Engle–Granger cointegration tests |
| Portfolio accounting | Multi-asset signed long/short quantities, cash, average-cost positions, realized/unrealized P&L, equity, exposure and simplified capital constraints |
| Backtesting | Close-based strategy decisions, next observed open execution, atomic order batches, commissions and adverse slippage |
| Evaluation | Cumulative/annualized returns, volatility, Sharpe, Sortino, Calmar, drawdown, VaR/CVaR, benchmark comparison and journal-derived trade statistics |
| Reporting | JSON metrics and experiment metadata, CSV equity/trades/positions, headless PNG charts |
| Quality assurance | Deterministic unit and integration tests, strict type checking, formatting, coverage, locked dependencies and CI configuration |

## Architecture

```mermaid
flowchart TD
    A[Yahoo Finance] --> B[Data loader]
    B --> C[Normalization and validation]
    C --> D[Parquet cache]
    D --> E[Statistical research]
    D --> F[MarketBars]
    E --> G[Strategy]
    F --> H[Backtest engine]
    G --> H
    H --> I[Portfolio and execution journal]
    I --> J[Performance metrics]
    I --> K[Trade and position exports]
    J --> L[Research report]
    K --> L
```

Only the data layer retrieves market data. The engine consumes standardized daily bars, passes observed close history to strategies, and processes signed target quantities at the next available supplied open. Statistics, reporting and strategies reuse the shared package rather than duplicating the accounting or execution engine.

## Repository structure

```text
quantitative-trading-lab/
├── src/quantlab/
│   ├── data/             # Download, validation, normalization and cache
│   ├── statistics/       # Time-series and econometric utilities
│   ├── backtesting/      # Execution, accounting, market bars and results
│   ├── strategies/       # Strategy protocol
│   ├── metrics/          # Performance, risk and benchmark metrics
│   └── visualization/    # Exports, plots and reports
├── projects/              # Independent research projects
├── tests/
│   ├── unit/              # Individual component tests
│   └── integration/       # End-to-end tests
├── scripts/               # Demos, historical smoke test and local checks
├── docs/                  # Methodology and implementation documentation
├── data/cache/            # Local cached data (generated)
├── results/               # Local research reports (generated)
├── pyproject.toml
├── uv.lock
├── README.md
└── ROADMAP.md
```

## Technology

- Python 3.12
- uv for environment and dependency management
- NumPy and Pandas for numerical and time-series analysis
- SciPy and Statsmodels for statistics
- yfinance for market data
- PyArrow / Parquet for local data storage
- Matplotlib for visualization
- Pytest, pytest-cov, Ruff, Mypy and GitHub Actions for engineering quality

## Getting started

Install Python 3.12 and [uv](https://docs.astral.sh/uv/). Clone or download the repository, open a terminal at its root, and install the locked dependencies:

```powershell
uv sync --locked --python 3.12
uv run --locked python --version
uv run --locked python -c "import quantlab; print(quantlab.__file__)"
```

Run the full automated test suite:

```powershell
uv run --locked pytest
```

The automated suite uses deterministic or mocked input rather than live Yahoo Finance requests.

## Generate an example research report

Run the offline demonstration without downloading market data:

```powershell
uv run --locked python scripts/report_demo.py --output-dir results/example
```

It simulates a scheduled long/short position and a fixed-quantity buy-and-hold benchmark using synthetic prices. It demonstrates accounting, evaluation and reporting; it does not establish a trading edge.

Each run produces a new directory:

```text
results/example/
├── metrics.json
├── metadata.json
├── equity.csv
├── trades.csv
├── positions.csv
└── figures/
    ├── equity.png
    ├── drawdown.png
    ├── returns.png
    └── positions.png
```

The metadata records experiment parameters, data provenance, modeling assumptions and software versions. Reports use a headless plotting backend and can be generated without opening interactive chart windows.

Output directories must be new. Choose a different name for each subsequent run to avoid overwriting previous results.

## Test with historical market data

The manual historical smoke test downloads a small equity and cryptocurrency sample, validates/cache-round-trips the data, runs a fixed-quantity buy-and-hold simulation and generates separate reports.

```powershell
uv run --locked python scripts/phase0_live_smoke.py --live --output-dir results/historical_smoke
```

The default cases are AAPL and BTC-USD over the requested interval from 2025-01-02 (inclusive) to 2025-02-01 (exclusive). They are simulated independently because their trading calendars differ. Equity and crypto examples use 252 and 365 daily periods per year respectively.

The explicit `--live` flag allows network access; the historical smoke run is not part of automated CI. Provider connectivity, data availability and returned observations may vary. If rerunning, choose a fresh output directory. Do not substitute fabricated data for a failed historical retrieval.

## Engineering checks

On Windows, run the repository's existing PowerShell quality-check script:

```powershell
./scripts/check.ps1
```

Alternatively, run the individual checks:

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src
uv run --locked pytest --cov=quantlab --cov-report=term-missing --cov-report=html --cov-report=xml
uv build
```

Run only the integration suite with:

```powershell
uv run --locked pytest tests/integration/test_phase0_pipeline.py -v
```

Integration tests exercise cache integrity, timestamp precision, causal statistics, execution timing, accounting, benchmark comparison, report artifacts, missing sessions and mixed-calendar rejection. The separate historical smoke script is also tested using mocked data.

See the [validation guide](docs/phase0_validation.md) and [completion record](docs/phase0_completion.md) for verification procedures and recorded results. No repository-wide coverage value or CI passing status is asserted here without corresponding evidence.

## Research conventions

- **Market data:** yfinance is the only provider. Daily Yahoo-reported OHLC and separately reported adjusted closes are retained; adjusted closes are not assumed to be executable prices.
- **Dates and calendars:** session labels are timezone-naive midnight dates, normalized to nanosecond precision. Alignment uses observed sessions; prices are not forward-filled to invent tradable bars. Execution requires synchronized compatible calendars and one explicit quote currency.
- **Time ordering:** signals are generated after a session's close using observed history; accepted fills occur at the next supplied open. The final close does not force liquidation.
- **Costs and accounting:** configurable fixed commissions, commission bps and adverse slippage. Slippage is already embedded in fill prices; commissions are already reflected in equity. Neither should be deducted again.
- **Risk and benchmarks:** use explicit annualization, consistent currency and price basis, comparable costs and matching valuation dates. Undefined metrics remain unavailable rather than being replaced by misleading values.
- **Evaluation:** separate research, training, validation and out-of-sample test periods chronologically. Fit pair selection, hedge ratios and parameters only on eligible historical data. Document multiple testing, selection uncertainty and failures.

## Strategy projects

The shared research infrastructure has been implemented. Individual strategy studies will live in independent project directories and reuse this package.

| Project | Research focus | Status |
| --- | --- | --- |
| 01 — Pairs trading | Return correlation, training-period cointegration, hedge ratio estimation, spread Z-scores, long/short simulation and out-of-sample evaluation | Planned — next project |

Subsequent projects will progressively explore traditional statistical strategies, portfolio optimization, machine learning and reinforcement learning. See [ROADMAP.md](ROADMAP.md) for the ordered research catalog, implementation history and current checkpoint.

## Documentation

- [Development roadmap and research catalog](ROADMAP.md)
- [Data sources and conventions](docs/data_sources.md)
- [Statistical utilities](docs/statistics.md)
- [Portfolio accounting](docs/portfolio.md)
- [Backtesting and execution](docs/backtesting.md)
- [Performance and risk metrics](docs/metrics.md)
- [Visualization and reporting](docs/reporting.md)
- [End-to-end validation and methodology](docs/phase0_validation.md)
- [Infrastructure completion record](docs/phase0_completion.md)

## Data and generated artifacts

Third-party market data, Parquet cache files and root-level generated results are intended to remain local. Configure Git to ignore `/results/` and local data/cache outputs. Do not redistribute downloaded market data without checking the applicable source terms. Commit source code, tests, documentation and the dependency lockfile; intentionally publish only permitted, reproducible research artifacts.

## Limitations

This framework is a simplified, daily, price-only historical simulator. Yahoo Finance is not a guaranteed exchange-grade feed and may revise or omit observations. The system does not model actual borrow availability, borrowing/financing fees, dividends or split events, FX conversion, realistic broker liquidation, order-book liquidity or market impact. It does not establish complete exchange-calendar coverage or simultaneous cross-market execution.

Synthetic fixtures establish arithmetic and software behavior, not profitability. Historical performance does not demonstrate future results or readiness for live trading.
