"""Headless Matplotlib figures from validated report inputs."""

from __future__ import annotations

from typing import Any

import pandas as pd
from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.dates import AutoDateLocator, ConciseDateFormatter
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, PercentFormatter

from quantlab.metrics.performance import periodic_returns
from quantlab.metrics.risk import drawdown_series

_STRATEGY = "#2166ac"
_BENCHMARK = "#777777"
_NEGATIVE = "#b45309"
_BUY = "#0f766e"
_SELL = "#b91c1c"


def _figure(height: float = 3.6) -> Figure:
    figure = Figure(figsize=(9, height), layout="constrained")
    # Attach an offscreen canvas without changing the global pyplot backend.
    FigureCanvasAgg(figure)
    return figure


def _style(ax: Axes, *, dates: bool = False) -> None:
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)

    if dates:
        locator = AutoDateLocator()  # type: ignore[no-untyped-call]
        formatter = ConciseDateFormatter(locator)  # type: ignore[no-untyped-call]

        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(formatter)
        ax.set_xlabel("Session")


def equity_plot(
    equity: pd.Series[Any],
    benchmark_equity: pd.Series[Any] | None = None,
    *,
    benchmark_name: str = "Benchmark",
) -> Figure:
    """Compare growth on a common base of 100; inputs validated by the report."""
    figure = _figure()
    ax = figure.add_subplot()
    ax.plot(
        equity.index.to_numpy(),
        equity.to_numpy(dtype=float) / float(equity.iloc[0]) * 100,
        color=_STRATEGY,
        label="Strategy",
        marker="." if len(equity) == 1 else None,
    )
    if benchmark_equity is not None:
        ax.plot(
            benchmark_equity.index.to_numpy(),
            benchmark_equity.to_numpy(dtype=float)
            / float(benchmark_equity.iloc[0])
            * 100,
            color=_BENCHMARK,
            linestyle="--",
            label=benchmark_name,
            marker="." if len(benchmark_equity) == 1 else None,
        )
    ax.legend()
    ax.set(title="Equity curve", ylabel="Indexed equity (start = 100)")
    _style(ax, dates=True)
    return figure


def drawdown_plot(equity: pd.Series[Any]) -> Figure:
    """Plot nonpositive relative drawdown, including values below -100%."""
    drawdown = drawdown_series(equity)
    figure = _figure()
    ax = figure.add_subplot()
    dates = drawdown.index.to_numpy()
    values = drawdown.to_numpy(dtype=float)
    bottom = min(-0.01, float(drawdown.min()) * 1.05)
    ax.axhline(0, color=_BENCHMARK, linewidth=0.8)
    ax.fill_between(dates, values, 0, color=_NEGATIVE, alpha=0.2)
    ax.plot(dates, values, color=_NEGATIVE, marker="." if len(drawdown) == 1 else None)
    ax.set_ylim(bottom=bottom, top=-bottom * 0.03)
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1))
    ax.set(title="Drawdown from running peak", ylabel="Drawdown")
    _style(ax, dates=True)
    return figure


def returns_plot(equity: pd.Series[Any]) -> Figure:
    """Histogram of valid close-to-close simple returns (not annualized)."""
    figure = _figure()
    ax = figure.add_subplot()
    ax.set(
        title="Distribution of periodic returns", xlabel="Return", ylabel="Observations"
    )
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    if (equity <= 0).any():
        message = "Unavailable: nonpositive equity during the run."
    elif len(equity) < 2:
        message = "Unavailable: no close-to-close intervals."
    else:
        returns = periodic_returns(equity)
        # Avoid a wide artificial range around a constant or single return.
        count = len(returns)
        bins = min(30, max(3, int(count**0.5)))
        if float(returns.min()) == float(returns.max()):
            center = float(returns.iloc[0])
            width = max(abs(center) * 0.05, 0.0001)
            ax.hist(
                returns.to_numpy(dtype=float),
                bins=[center - width, center + width],
                color=_STRATEGY,
            )
        else:
            ax.hist(returns.to_numpy(dtype=float), bins=bins, color=_STRATEGY)
        ax.axvline(0, color=_BENCHMARK, linestyle="--", linewidth=1)
        _style(ax)
        return figure
    ax.text(0.5, 0.5, message, transform=ax.transAxes, ha="center", va="center")
    ax.set_xticks([])
    ax.set_yticks([])
    return figure


def positions_plot(positions: pd.DataFrame, trades: pd.DataFrame) -> Figure:
    """Signed close quantities and buy/sell markers at actual fill dates."""
    figure = _figure(height=max(3.6, len(positions.columns) * 2.5 + 0.6))
    figure.suptitle("Positions and executed fills")
    if len(positions.columns) == 0:
        ax = figure.add_subplot()
        ax.text(0.5, 0.5, "No executed fills.", transform=ax.transAxes, ha="center")
        ax.set_axis_off()
        return figure

    for i, symbol in enumerate(positions.columns, start=1):
        ax = figure.add_subplot(len(positions.columns), 1, i)
        ax.step(
            positions.index.to_numpy(),
            positions[symbol].to_numpy(dtype=float),
            where="post",
            color=_STRATEGY,
            label="Quantity",
        )
        ax.axhline(0, color=_BENCHMARK, linewidth=0.8)
        for side, color, marker in (("BUY", _BUY, "^"), ("SELL", _SELL, "v")):
            fills = trades.loc[(trades["symbol"] == symbol) & (trades["side"] == side)]
            if not fills.empty:
                ax.scatter(
                    fills["execution_at"].to_numpy(),
                    fills["quantity_after"].to_numpy(dtype=float),
                    color=color,
                    marker=marker,
                    s=65,
                    label=side,
                    zorder=3,
                )
        ax.set_title(str(symbol), loc="left")
        ax.set_ylabel("Signed quantity")
        ax.legend(loc="best", fontsize="small")
        _style(ax, dates=True)
    return figure
