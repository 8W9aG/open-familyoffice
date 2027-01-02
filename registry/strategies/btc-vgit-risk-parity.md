# BTC-USD and VGIT trend-filtered risk parity

## In brief

- **Claim:** Pairing `BTC-USD` with `VGIT` under trend-filtered risk parity tests whether Bitcoin and intermediate Treasuries alone deliver high Sharpe at near-zero equity beta.
- **Rule:** Monthly, hold each asset with positive 126-day return, inverse-volatility weighted over 63 days, scaled to 10% volatility, bills otherwise.
- **Result:** 6.21% a year, 6.85% volatility, Sharpe 0.69, Sortino 1.03, max drawdown -20.15%; candidate.

## Thesis

`BTC-USD` exhibits a 0.099 daily correlation with aggregate bonds (`docs/tickers/BTC-USD.md`). Pairing Bitcoin with intermediate US Treasuries (`VGIT`) without gold or equities tests whether a pure sovereign-and-Bitcoin risk-parity sleeve sustains high risk-adjusted returns ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)).

## Result

From `2010-06-02` to `2026-12-30` (`5,473` sessions), the strategy returned 6.21% net per year with 6.85% volatility, a 0.69 Sharpe ratio, and a -20.15% maximum drawdown, compared with 0.80 Sharpe and -82.59% drawdown for buy-and-hold. Market beta was -0.033 (SE 0.008), Fama-French five-factor plus momentum alpha reached +5.62% per year (SE 1.78%, R² 0.021), and post-2018 out-of-sample Sharpe reached +0.94 versus +0.84 for the benchmark. It passed DSR (0.998) and drawdown checks, earning `candidate`, while missing StepM and excess-after-costs-and-tax checks.
