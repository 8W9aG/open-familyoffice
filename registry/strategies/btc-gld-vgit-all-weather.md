# BTC-USD, GLD, and VGIT all-weather triad

## In brief

- **Claim:** Pairing `BTC-USD`, `GLD`, and `VGIT` under trend-filtered inverse-volatility sizing balances inflation, growth, and deflation regimes without equity beta.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 11% volatility, bills otherwise.
- **Result:** 8.55% a year, 8.83% volatility, Sharpe 0.81, Sortino 1.18, max drawdown -16.87%; candidate.

## Thesis

`BTC-USD` shows 0.116 correlation with `GLD` and 0.099 with `AGG` (`docs/tickers/BTC-USD.md`). Combining digital scarcity, physical gold, and intermediate US Treasuries under volatility management ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should generate uncorrelated returns across monetary regimes ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)).

## Result

From `2005-10-04` to `2026-12-30` (`6,645` sessions), the strategy returned 8.55% net per year with 8.83% volatility, a 0.81 Sharpe ratio, and a -16.87% maximum drawdown, compared with 0.74 Sharpe and -81.34% drawdown for buy-and-hold. Market beta was 0.000 (SE 0.011), Fama-French five-factor plus momentum alpha reached +7.26% per year (SE 1.91%, R² 0.025), and post-2018 out-of-sample Sharpe reached +0.97 versus +0.81 for the benchmark. It passed DSR (1.000), StepM, and drawdown checks, earning `candidate`, though it missed the excess-after-costs-and-tax check against buy-and-hold.
