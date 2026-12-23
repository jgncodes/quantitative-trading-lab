# Visualization and reporting (Phase 0, Step 9)

The reporting layer consumes the existing `BacktestResult` from the
Step 7 engine and `PerformanceSummary` from Step 8. It does not retrieve
market data, generate signals, execute trades, or modify accounting.
It is reusable by every strategy project.

## Installation

From the existing repository root:

```powershell
uv add "matplotlib>=3.10,<3.11"
```

Matplotlib is a runtime dependency because reporting is part of the core.
Version 3.10.8 was used in isolated verification. Let uv update your
existing `pyproject.toml` and `uv.lock`; do not replace either file.
No other provider, runtime dependency, or CI workflow change is required.

## Run the synthetic demo

```powershell
uv run python scripts/report_demo.py --output-dir results/step9_demo
```

Choose a **new** output directory for each run. If the directory exists,
the writer raises `FileExistsError`. Choose a new name rather than
overwriting a previous experiment. The demo reuses the scheduled strategy
and baseline from `scripts/metrics_demo.py`. No yfinance calls are made.

Expected terminal output includes final equity USD 10,367, cumulative
return 3.67% and maximum drawdown 0%. There are only three close-to-close
return intervals. Annualized and tail metrics are not reliable evidence
of a trading edge.

## Generated files

```text
results/step9_demo/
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

| Artifact | Contents |
| --- | --- |
| `metrics.json` | Step 8 nested summary, decimal returns and ratios, undefined values as JSON null |
| `metadata.json` | Researcher-supplied parameters, source/provenance and assumptions; actual period, frequency, risk-free rate, confidence and software versions |
| `equity.csv` | Every close valuation, exposure, costs, turnover, drawdown, periodic return and optional original benchmark equity |
| `trades.csv` | Accepted fills in journal order; signal date, execution date, signed quantity, execution price, fee and immediate ledger effects |
| `positions.csv` | Close signed quantities for every symbol with at least one executed fill |
| `figures/equity.png` | Indexed strategy equity and optional benchmark, independently rebased to 100 |
| `figures/drawdown.png` | Nonpositive fractional drawdowns displayed as percentages |
| `figures/returns.png` | Histogram of observed simple close-to-close returns |
| `figures/positions.png` | Close quantity step lines and buy/sell markers on actual execution sessions, one panel per traded symbol |

CSV timestamps are session labels, not precise times of day; monetary
values use the common quote currency specified by the researcher. A
blank CSV field corresponds to an undefined/missing value. JSON returns
and drawdowns are decimal fractions; plots use percentages or indexed
equity as labeled. Plot labels and CSV values must not be interpreted as
dollar values unless a USD basis is documented.

## API

```python
from quantlab.visualization.reports import ReportMetadata, generate_report

metadata = ReportMetadata(
    strategy_name="example",
    parameters={"entry_z": 2.0, "exit_z": 0.0},
    data_provenance={
        "source": "yfinance",
        "symbols": ["A", "B"],
        "cache_manifest_sha256": "<actual manifest checksum>",
        "retrieved_at": "<actual retrieval timestamp>",
    },
    assumptions={
        "execution": "close signal, next supplied open",
        "price_basis": "document your actual OHLC basis",
        "borrow_fees": "not modeled",
        "currency": "USD",
        "costs": {"fixed_commission": 2, "slippage_bps": 0},
    },
)

# result is an existing BacktestResult, not a new simulation.
summary = generate_report(
    result,
    "results/example_run_01",
    metadata=metadata,
    periods_per_year=252,
)
```

The values in this snippet are illustrative placeholders, not verified
market data. For historical experiments record actual symbols, inclusive
start/exclusive requested end, retrieval time, provider and price
adjustment options, cache identity/checksums and the tested date range.
Record strategy parameters, formation/test split, random seed if any,
capital/exposure limits, commissions, slippage, benchmark construction,
and the Git commit if available. The report automatically records the
observed first/last session and annualization settings, but cannot infer
the engine configuration or data provenance from a result. Caller
metadata must be truthful, JSON-compatible and use string keys.
Nonfinite JSON numbers and unsupported values fail before creating a
report directory.

To include a benchmark, set `metadata.benchmark_name` and supply
`benchmark_equity=benchmark_result.equity_frame()["equity"]`. The
benchmark may start at a different nominal amount, but must have the
same valuation index as the strategy and strictly positive equity
throughout. Comparison assumptions should be consistent (costs,
currency, execution and price basis). Step 8 validates these series;
the reporting layer does not silently align or fetch benchmark data.

## Implementation decisions

- `exports.py`: tabular journal reconstruction. `trades_frame` is one row
  per fill, with one-based fill and batch IDs. Rejected, noop and expired
  decisions are not fills. A buy can cover a short; a sell can open a
  short. `quantity_after` is the authoritative post-fill signed holding.
  Positions are forward-carried across sessions with no fills; this is
  **not** forward-filling market prices. Untraded symbols are omitted.
  An empty trades table keeps its headers. A no-trade position CSV keeps
  the dates, with no symbol columns.
- `plots.py`: returns Matplotlib `Figure` objects for validated report
  inputs. Each uses `FigureCanvasAgg` directly; there is no pyplot GUI
  manager, interactive display, or global backend switch. In a short
  sample the return histogram is descriptive only. Position markers
  show post-fill quantities rather than price or signal time. Close
  valuations are not intraday histories. The separate panels are
  intended for the initial small research universe.
- `reports.py`: computes a Step 8 summary once, exports the files, and
  saves four PNGs. Fees and embedded slippage are not deducted again.
  The benchmark is original units in the CSV and rebased only in the
  plot. No fictitious first return is added; if equity is ever
  nonpositive, periodic returns are blank and the histogram displays an
  explanation. Drawdown remains available, including declines exceeding
  100%. A one-session run has no return intervals.
- Reports are intentionally written to fresh paths and are not a
  transactional multi-file store. An I/O error can leave partial
  outputs; `metadata.json` is written last. Inspect failed outputs,
  remove them deliberately or choose a new directory, then rerun.
  Reports assume trusted Step 7 results; they are not validators for
  arbitrary hand-edited journals. Metadata is descriptive, not a
  cryptographic reproducibility guarantee. Keep data/cache snapshots
  and uv.lock separately.

## Verification

```powershell
uv run pytest tests/unit/test_reports.py tests/unit/test_report_plots.py -v
uv run python scripts/report_demo.py --output-dir results/step9_demo
./scripts/check.ps1
```

These tests are written with standard-library unittest so they can also
run in restricted environments without pytest, while remaining
discoverable by the repository's pytest suite. They use deterministic
engine simulations, temporary directories, actual PNG decoding,
assertions on plotted data (rather than exact pixels), and no display
or market requests. No CI modification is required. Because each run
requires a fresh output directory, use a different demo path if it has
already been generated.

Do not commit generated reports or historical data indiscriminately.
If the root ignore file does not already exclude these outputs, add
`/results/` for the root demo directory; later strategy folders can
choose which research artifacts to publish.

## README update (suggested)

Under core features add: "Headless backtest reports: JSON metrics and
experiment metadata, CSV equity/trades/positions and PNG performance,
drawdown, return distribution and executed-position charts."

Add the demo and verification commands above to the usage section.
