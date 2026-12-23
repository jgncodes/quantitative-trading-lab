# Quantitative Trading Lab

A quantitative finance research laboratory focused on the
implementation, evaluation, and comparison of algorithmic
trading strategies using historical financial market data.

## Overview

This repository is an educational software engineering and
quantitative finance project exploring:

- Statistical arbitrage
- Mean reversion
- Momentum trading
- Stochastic processes
- Portfolio optimization
- Risk management
- Machine learning
- Deep learning
- Reinforcement learning

Each research project is implemented independently while
sharing a common quantitative research infrastructure.

## Objectives

- Understand the mathematical foundations of quantitative trading.
- Implement strategies using historical market data.
- Develop reproducible backtesting experiments.
- Evaluate strategies using standardized performance metrics.
- Investigate market inefficiencies and strategy limitations.
- Maintain professional software engineering standards.

## Technology Stack

- Python 3.12
- uv
- Hatchling

Additional numerical, statistical, and market data
dependencies will be introduced incrementally.

Yahoo Finance, through yfinance, is the planned initial
market data source.

## Installation

Install uv by following the official documentation:

https://docs.astral.sh/uv/getting-started/installation/

From the repository root, run:

```bash
uv python install 3.12
uv sync --locked
```

Verify the installation:

```bash
uv run python -c "import quantlab; print('Installation successful')"
```

## Development

Install the project and development dependencies:

```bash
uv sync --locked
```

### Run Tests

```bash
uv run pytest
```

### Code Coverage

```bash
uv run pytest --cov=quantlab --cov-report=term-missing
```

Generate an HTML coverage report:

```bash
uv run pytest --cov=quantlab --cov-report=html
```

The report is generated at `htmlcov/index.html`.

### Linting and Formatting

```bash
uv run ruff check .
uv run ruff format --check .
```

Automatically fix supported linting issues and format code:

```bash
uv run ruff check . --fix
uv run ruff format .
```

### Static Type Checking

```bash
uv run mypy src
```

### Run All Quality Checks (Windows)

```powershell
.\scripts\check.ps1
```

### Continuous Integration

GitHub Actions runs automated tests, coverage reporting,
linting, formatting, static type checking, and package
build verification on Windows and Linux.

Automated tests use deterministic data and do not require
live market data services or API credentials.

## Repository Structure

- `src/quantlab/`: Shared research infrastructure.
- `projects/`: Individual quantitative finance experiments.
- `tests/`: Automated tests.
- `data/`: Local market data storage.
- `configs/`: Experiment configurations.
- `docs/`: Technical documentation.

## Historical Market Data

The shared `quantlab.data` module provides historical
market data collection through Yahoo Finance using
the `yfinance` library.

### Supported Instruments

- Stocks
- Exchange-traded funds (ETFs)
- Cryptocurrencies
- Other compatible Yahoo Finance instruments

### Example

<!-- ```python
from quantlab.data import load_historical_data

data = load_historical_data(
    tickers=["AAPL", "SPY", "BTC-USD"],
    start_date="2020-01-01",
    end_date="2026-01-01",
)

print(data["AAPL"].head())
``` -->

The loader returns one Pandas DataFrame per ticker.

### Data Conventions

- Daily historical observations.
- Inclusive start dates and exclusive end dates.
- Automatic OHLC price adjustment disabled.
- Separate adjusted closing prices when available.
- Missing prices are not forward-filled.
- Individual asset trading calendars are preserved.
- Failed or incomplete ticker downloads raise explicit errors.

### Demonstration

Run the historical market data demonstration:

```bash
uv run python scripts/download_demo.py
```

This demonstration requires an internet connection.

Automated tests use mocked Yahoo Finance responses
and do not require network access.

Historical market data is intended for educational
research and is not guaranteed to be complete or accurate.

## Mathematical and Statistical Utilities

The shared `quantlab.statistics` package provides
reusable mathematical and econometric functionality
for quantitative financial research.

### Supported Functionality

- Simple and logarithmic returns
- Rolling means and standard deviations
- Rolling Z-scores
- Pearson correlation matrices
- Covariance matrices
- Annualized and rolling volatility
- Augmented Dickey-Fuller tests
- Engle-Granger cointegration tests

### Example

```python
from quantlab.data import (
    Instrument,
    get_market_data,
    align_prices,
)

from quantlab.statistics import (
    simple_returns,
    correlation_matrix,
    cointegration_test,
)

instruments = [
    Instrument("KO", "equity", "USD"),
    Instrument("PEP", "equity", "USD"),
]

data = get_market_data(
    instruments,
    start_date="2020-01-01",
    end_date="2026-01-01",
)

prices = align_prices(data)
returns = simple_returns(prices)

print(correlation_matrix(returns))
print(cointegration_test(prices["KO"], prices["PEP"]))
```

### Statistical Demonstration

Run the deterministic synthetic demonstration:

```bash
uv run python scripts/statistics_demo.py
```

Run the demonstration using historical market data:

```bash
uv run python scripts/statistics_demo.py --live
```

See [Statistical Methodology](docs/statistics.md)
for mathematical conventions, assumptions, missing-data
handling, and research limitations.

## Portfolio Accounting and Position Management

The shared `quantlab.backtesting` package provides a
multi-asset portfolio accounting system for simulated
financial transactions.

### Supported Functionality

- Cash management
- Long and short positions
- Fractional quantities
- Weighted average entry prices
- Position reductions, closures and reversals
- Realized and unrealized profit and loss
- Transaction fee accounting
- Portfolio equity calculations
- Gross and net market exposure
- Configurable gross leverage constraints
- Atomic multi-asset transactions
- Immutable trade records and portfolio snapshots

### Example

```python
from quantlab.backtesting.models import Fill
from quantlab.backtesting.portfolio import Portfolio

portfolio = Portfolio(initial_cash=10_000)

portfolio.execute_batch(
    fills=[
        Fill("A", 25, 100, fee=2),
        Fill("B", -25, 100, fee=2),
    ],
    prices={"A": 100, "B": 100},
)

snapshot = portfolio.snapshot(
    prices={"A": 110, "B": 95},
)

print(snapshot.equity)
print(snapshot.unrealized_pnl)
```

### Demonstration

Run the deterministic offline portfolio demonstration:

```bash
uv run python scripts/portfolio_demo.py
```

The accounting system is intended for educational
simulation. It does not model brokerage-specific margin,
corporate actions, financing, or short borrowing costs.

See [Portfolio Accounting Methodology](docs/portfolio.md)
for implementation details, mathematical conventions,
capital constraints, and simulation limitations.

## Backtesting and Execution Engine

The shared `quantlab.backtesting` package provides a
chronological, multi-asset historical trading simulator.

### Supported Functionality

- Daily historical market simulation
- Next-session-open execution
- Long and short target positions
- Multi-asset order generation
- Fixed and percentage-based commissions
- Adverse execution slippage
- Atomic multi-asset transactions
- Capital and leverage constraints
- Historical portfolio valuation
- Dated order and trade journals
- Exposure, turnover and cost tracking
- Causal strategy contexts

Strategies implement `on_close(context)` and return
absolute signed target quantities, or `None` to hold.

### Demonstrations

Run the deterministic synthetic demonstrations:

    uv run python scripts/backtest_demo.py

Run the optional historical market demonstration:

    uv run python scripts/backtest_demo.py --live

The historical demonstration uses Yahoo Finance through
the existing market data and caching infrastructure.

See [Backtesting Methodology](docs/backtesting.md)
for execution assumptions, strategy interfaces, data
requirements, mathematical conventions and limitations.

The backtesting engine is intended for educational
research and is not a live trading platform.

## Performance and Risk Metrics

The shared `quantlab.metrics` package provides standardized
evaluation of historical trading simulations.

### Supported Metrics

- Cumulative and annualized returns
- Annualized volatility
- Sharpe and Sortino ratios
- Drawdown series and maximum drawdown
- Calmar ratio
- Historical Value at Risk (VaR)
- Conditional Value at Risk (CVaR)
- Benchmark comparison
- Alpha and beta
- Closing-fill win rate and profit factor
- Transaction costs and portfolio turnover
- Realized and unrealized profit and loss

### Example

```python
from quantlab.metrics.summary import summarize_backtest

summary = summarize_backtest(
    result,
    periods_per_year=252,
    annual_risk_free_rate=0.0,
    confidence=0.95,
)

print(summary.cumulative_return)
print(summary.sharpe_ratio)
print(summary.maximum_drawdown)
```

### Demonstration

Run the deterministic performance evaluation example:

```bash
uv run python scripts/metrics_demo.py
```

The evaluation module explicitly handles undefined metrics,
insufficient observations, insolvency, and mismatched
benchmark data.

Trading costs already reflected in portfolio equity are
not deducted again.

See [Performance and Risk Methodology](docs/metrics.md)
for mathematical definitions, evaluation conventions,
assumptions, and limitations.

## Development Roadmap

Development is organized into incremental phases.

See [ROADMAP.md](ROADMAP.md) for the complete development
plan, implementation progress, and future research projects.

## Project Status

Under active development.

The initial phase focuses on establishing the shared
quantitative research infrastructure before implementing
individual trading strategies.

## Disclaimer

This repository is intended exclusively for educational
and research purposes.

It does not provide financial advice and is not intended
for live trading or real-money execution.
