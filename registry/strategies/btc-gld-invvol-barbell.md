# BTC-USD and GLD trend-filtered inverse-volatility barbell

## In brief

- **Claim:** Pairing `BTC-USD` with `GLD` under a 200-day trend filter and inverse-volatility sizing harvests hard-asset compounding at low equity beta.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 14% volatility, bills otherwise.
- **Result:** 12.28% a year, 13.08% volatility, Sharpe 0.83, Sortino 1.21, max drawdown -31.06%; candidate.

## Thesis

`BTC-USD` carries 0.116 daily correlation with `GLD` and 0.253 with `SPY` (`docs/tickers/BTC-USD.md`), consistent with Liu and Tsyvinski (2021) ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)). Combining digital scarcity with physical gold under volatility scaling ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should raise Sharpe and cut drawdowns while keeping equity-market correlation near zero.

## Result

From `2005-10-04` to `2026-12-30` (`6,645` sessions), the strategy returned 12.28% net per year with 13.08% volatility, a 0.83 Sharpe ratio, and a -31.06% maximum drawdown, compared with 0.76 Sharpe and -82.50% drawdown for buy-and-hold. Market beta stayed at 0.050, Fama-French five-factor plus momentum alpha reached +10.80% per year (SE 2.80%, R² 0.034), and post-2018 out-of-sample Sharpe reached +1.01 versus +0.82 for the benchmark. It passed DSR (1.000), StepM, and drawdown checks, earning `candidate`, though it missed the excess-after-costs-and-tax check against buy-and-hold.
