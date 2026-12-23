"""Check plot values and headless figure construction, not fragile pixels."""

from __future__ import annotations

from unittest import TestCase

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.dates import date2num

from quantlab.visualization.plots import (
    drawdown_plot,
    equity_plot,
    positions_plot,
    returns_plot,
)


def equity(values: list[float]) -> pd.Series[float]:
    return pd.Series(
        values, index=pd.date_range("2025-01-02", periods=len(values)), dtype=float
    )


class TestReportPlots(TestCase):
    def test_equity_rebases_each_curve_separately(self) -> None:
        figure = equity_plot(
            equity([100, 110, 105]), equity([50, 46, 60]), benchmark_name="Hold"
        )
        self.assertIsInstance(figure.canvas, FigureCanvasAgg)
        ax = figure.axes[0]
        np.testing.assert_allclose(ax.lines[0].get_ydata(), [100, 110, 105])
        np.testing.assert_allclose(ax.lines[1].get_ydata(), [100, 92, 120])
        self.assertEqual(ax.lines[1].get_label(), "Hold")

    def test_drawdown_keeps_sign_and_insolvency(self) -> None:
        figure = drawdown_plot(equity([100, 125, 100, -25]))
        np.testing.assert_allclose(
            figure.axes[0].lines[1].get_ydata(), [0, 0, -0.2, -1.2]
        )

    def test_histogram_contains_every_real_interval(self) -> None:
        figure = returns_plot(equity([100, 110, 99, 105]))
        self.assertEqual(sum(patch.get_height() for patch in figure.axes[0].patches), 3)

    def test_constant_return_histogram(self) -> None:
        figure = returns_plot(equity([100, 100, 100]))
        self.assertEqual(sum(patch.get_height() for patch in figure.axes[0].patches), 2)

    def test_unavailable_returns_explain_why(self) -> None:
        for values, message in (
            ([100], "no close-to-close"),
            ([100, 0], "nonpositive equity"),
        ):
            with self.subTest(values=values):
                figure = returns_plot(equity(values))
                self.assertIn(message, figure.axes[0].texts[0].get_text())
                self.assertEqual(len(figure.axes[0].patches), 0)

    def test_positions_mark_execution_not_signal(self) -> None:
        dates = pd.date_range("2025-01-02", periods=3)
        positions = pd.DataFrame({"A": [0, -10, 0]}, index=dates)
        trades = pd.DataFrame(
            {
                "symbol": ["A", "A"],
                "side": ["SELL", "BUY"],
                "execution_at": dates[1:],
                "quantity_after": [-10, 0],
            }
        )
        figure = positions_plot(positions, trades)
        ax = figure.axes[0]
        np.testing.assert_allclose(ax.lines[0].get_ydata(), [0, -10, 0])
        self.assertEqual(ax.lines[0].get_drawstyle(), "steps-post")
        for collection, expected_date, expected_y in zip(
            ax.collections, [dates[2], dates[1]], [0, -10], strict=True
        ):
            np.testing.assert_allclose(
                collection.get_offsets()[0], [date2num(expected_date), expected_y]
            )
        self.assertEqual(len(ax.collections), 2)

    def test_no_fills_plot_is_explicit(self) -> None:
        figure = positions_plot(pd.DataFrame(), pd.DataFrame())
        self.assertIn("No executed fills", figure.axes[0].texts[0].get_text())
