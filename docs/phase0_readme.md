# Suggested root README content

Merge the following content into the existing repository README. Preserve
accurate existing project information, license details and badges, and
only publish a CI badge or coverage value after verifying its workflow
and result. The links below assume the content is placed in the root README.

---

# Quantitative Trading Lab

An educational Python framework and collection of quantitative trading
research projects. The shared core covers historical data acquisition,
statistical analysis, portfolio accounting, event-ordered backtesting
and reproducible performance reporting.

The goal is to learn how quantitative approaches work, including when
and why they fail. This is not an automated real-money trading system.

## Project structure

```text
src/quantlab/       Shared research infrastructure
data/cache/         Local Parquet data and request metadata (not committed)
projects/           Independent strategy projects (beginning with pairs trading)
scripts/            Demonstrations and quality checks
tests/unit/         Deterministic component tests
tests/integration/  End-to-end tests
docs/               Methodology and development documentation
```

## Getting started

Install Python 3.12 and uv, clone the repository, and from its root run:

```powershell
uv sync --locked
uv run --locked python --version
uv run --locked pytest
```

Generate an offline example report:

```powershell
uv run --locked python scripts/report_demo.py --output-dir results/example
```

The report directory must be new. Outputs include metrics/metadata JSON,
equity/trades/positions CSV files and four PNG charts.

Optionally verify a small historical stock and cryptocurrency example
using Yahoo Finance, with an explicit network opt-in:

```powershell
uv run --locked python scripts/phase0_live_smoke.py --live --output-dir results/historical_smoke
```

The automated suite does not require a live Yahoo connection. Historical
data is not committed to the repository. Do not distribute data without
checking the applicable source terms.

## Engineering and research principles

- A Python 3.12 src-layout package with locked dependencies via uv,
  Ruff, Mypy, Pytest, and GitHub Actions.
- Daily historical observations via yfinance only.
- Explicit session alignment, prices and currency metadata.
- Close-based decisions, next observed open execution, signed target
  quantities, explicit commissions and slippage.
- Chronological evaluation, no look-ahead, documented limitations
  and price/cost/calendar assumptions.
- Comparable baselines and standardized machine-readable reports.

## Documentation

- [Development roadmap](ROADMAP.md)
- [Data sources and conventions](docs/data_sources.md)
- [Statistical utilities](docs/statistics.md)
- [Portfolio accounting](docs/portfolio.md)
- [Backtesting](docs/backtesting.md)
- [Performance and risk metrics](docs/metrics.md)
- [Visualization and reporting](docs/reporting.md)
- [Phase 0 validation and methodology](docs/phase0_validation.md)
- [Phase 0 completion record](docs/phase0_completion.md)

## Strategy projects

The first planned project is pairs trading: return-correlation screening,
training-only cointegration and hedge estimation, rolling spread Z-scores,
long/short simulation and out-of-sample evaluation. See the roadmap for
the full progressive research catalog.

## Limitations

This is a simplified historical simulator using daily Yahoo-reported
OHLC data. It does not account for dividend/split events, financing,
actual borrowing availability, brokerage liquidation, order-book
liquidity or market impact. Dates are observed session labels, not
proof of simultaneous execution or complete calendar coverage. Results
do not demonstrate future profitability or readiness for live trading.
