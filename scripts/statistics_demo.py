"""Demonstrates statistical utilities with synthetic or cached Yahoo data"""

import argparse

import numpy as np
import pandas as pd

from quantlab.statistics import (
    adf_test,
    annualized_volatility,
    cointegration_test,
    correlation_matrix,
    covariance_matrix,
    simple_returns,
    z_score,
)


def main() -> None:
    """Run a deterministic example, optionally using historical stock data"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Use Yahoo Finance/cache")
    args = parser.parse_args()

    if args.live:
        from quantlab.data import Instrument, align_prices, get_market_data

        data = get_market_data(
            [Instrument("KO", "equity", "USD"), Instrument("PEP", "equity", "USD")],
            start_date="2020-01-01",
            end_date="2026-01-01",
        )
        prices = align_prices(data, field="adjusted_close", join="inner")
        print("Historical KO/PEP data (not a trading recommendation)")
    else:
        rng = np.random.default_rng(42)
        x = 100 + rng.normal(size=400).cumsum()
        y = 5 + 2 * x + rng.normal(scale=0.5, size=400)
        prices = pd.DataFrame({"A": x, "B": y})
        print("Synthetic cointegrated price example")

    returns = simple_returns(prices)
    print("\nReturns:\n", returns.tail())
    print("\nReturn correlations:\n", correlation_matrix(returns))
    print("\nReturn covariances:\n", covariance_matrix(returns))
    print(
        "\n20-observation price Z-scores (not spread signals):\n",
        z_score(prices, 20).tail(),
    )
    for symbol in prices.columns:
        print(
            f"\n{symbol} annualized volatility: "
            f"{annualized_volatility(returns[symbol], periods_per_year=252):.2%}"
        )
        print(f"{symbol} ADF level test: {adf_test(prices[symbol])}")
        print(
            f"{symbol} ADF first-difference test: {adf_test(prices[symbol].diff().dropna())}"
        )
    print(
        "\nEngle-Granger test:",
        cointegration_test(prices.iloc[:, 0], prices.iloc[:, 1]),
    )
    print("\nThese are descriptive research statistics, not trading signals.")


if __name__ == "__main__":
    main()
