# XAR, GLD, and VGIT three-pillar all-weather sleeve

## In brief

- **Claim:** Combining `XAR`, `GLD`, and intermediate Treasuries (`VGIT`) under trend-filtered inverse-volatility weighting delivers strong risk-adjusted returns with near-zero equity beta.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted (63 days) to a 12% target; park excluded sleeves in bills.
- **Result:** Net +8.74%/yr, Sharpe +0.75, max drawdown -18.39%, DSR 1.000, StepM pass; candidate.

## Thesis

`docs/tickers/XAR.md` (`data_through: 2026-12-29`) documents near-zero correlations between `XAR` and bonds (`AGG` 0.071) and gold (`GLD` 0.114). Grounded in [Booth and Fama (1992)](../../docs/literature/diversification-returns-asset-contributions.md) and [Berndt, Lustig, and Yeltekin (2012)](../../docs/literature/fiscal-shocks-debt-financing.md), three independent macro engines reduce portfolio covariance and smooth fiscal and aviation cycles.

## Result

Net annual return reached +8.74% at 9.52% volatility (+0.751 Sharpe vs +0.719 buy-and-hold), cutting max drawdown from -32.38% to -18.39% with a +0.074 market beta (`FF5 + momentum` alpha +6.13% ± 1.97%, `R^2` 0.087). Both DSR (1.000) and StepM pass. After 2010-12-31, Sharpe rises to +0.86 against the benchmark's +0.75.
