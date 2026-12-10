"""Offline, hand-worked example of a hypothetical long/short portfolio"""

from quantlab.backtesting.models import Fill, PortfolioSnapshot
from quantlab.backtesting.portfolio import Portfolio


def show(label: str, snapshot: PortfolioSnapshot) -> None:
    """Print the accounting state in dollars (example currency)"""
    print(f"\n{label}")
    print(f"  Cash:              {snapshot.cash:12,.2f}")
    print(f"  Holdings value:    {snapshot.holdings_value:12,.2f}")
    print(f"  Equity:            {snapshot.equity:12,.2f}")
    print(f"  Gross exposure:    {snapshot.gross_exposure:12,.2f}")
    print(f"  Net exposure:      {snapshot.net_exposure:12,.2f}")
    print(f"  Available cash:    {snapshot.available_cash:12,.2f}")
    print(f"  Realized P&L:      {snapshot.realized_pnl:12,.2f}")
    print(f"  Unrealized m P&L:    {snapshot.unrealized_pnl:12,.2f}")
    print(f"  Total fees:        {snapshot.total_fees:12,.2f}")
    print(f"  Net P&L:           {snapshot.net_pnl:12,.2f}")
    leverage = snapshot.gross_leverage
    print(
        f"  Gross leverage:    {leverage:.4f}x"
        if leverage is not None
        else "  Gross leverage:    undefined (nonpositive equity)"
    )


def main() -> None:
    """Open, mark and close a synthetic pair; no network requests."""
    portfolio = Portfolio(initial_cash=10_000)
    show("Initial portfolio", portfolio.snapshot({}))
    opening_prices = {"A": 100.0, "B": 100.0}
    portfolio.execute_batch(
        [Fill("A", 25, 100, 2), Fill("B", -25, 100, 2)], opening_prices
    )
    show("Open long A and short B", portfolio.snapshot(opening_prices))
    closing_prices = {"A": 110.0, "B": 95.0}
    show("Mark open positions", portfolio.snapshot(closing_prices))
    portfolio.execute_batch(
        [Fill("A", -25, 110, 2), Fill("B", 25, 95, 2)], closing_prices
    )
    show("Closed portfolio", portfolio.snapshot({}))
    print(f"\nAccepted fills: {len(portfolio.trades)}")


if __name__ == "__main__":
    main()
