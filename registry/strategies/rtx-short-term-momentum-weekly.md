# RTX short-horizon weekly momentum

## In brief

- **Claim:** Weekly 21-day trend following on `RTX` tests whether its positive lag-1 daily autocorrelation (+0.029) extends to short-horizon momentum net of costs (Jegadeesh and Titman, 1993).
- **Rule:** Each week hold `RTX` scaled to a 15% annualized volatility target when its trailing 21-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +4.54%/yr net, Sharpe +0.05, max drawdown -39.5% versus buy-and-hold Sharpe +0.38 and -76.5% drawdown over 1962–2026; rejected.

## Thesis

In `docs/tickers/RTX.md`, `RTX` exhibits positive lag-1 daily autocorrelation (+0.029, 3.6x Bartlett SE) alongside negative lag-5 and lag-21 autocorrelation (-0.017). Grounded in Jegadeesh and Titman (1993), testing a 21-day weekly momentum gate measures whether short-horizon persistence survives multi-week mean reversion and 1.96 bps trading costs.

## Result

Over 16,267 trading days (`1962-05-08` to `2026-12-24`), the strategy was `rejected` with +4.54%/yr net, 11.49% volatility, a net Sharpe of +0.051, and a -39.47% maximum drawdown versus buy-and-hold's +0.383 Sharpe and -76.51% drawdown. Multi-week mean reversion and frequent whipsaws drove costs to 43% of gross Sharpe (failing Carver's 33% trading-speed cap), leaving DSR at 0.658 and FF5+momentum alpha at -2.05% ± 1.41% ($R^2 = 10.3\%$).
