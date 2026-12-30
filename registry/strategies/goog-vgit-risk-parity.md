# GOOG and VGIT platform-treasury risk parity

## In brief

- **Claim:** Pairing `GOOG` with intermediate Treasuries (`VGIT`) under trend-filtered inverse-volatility sizing cuts drawdowns sharply at low equity beta.
- **Rule:** Monthly hold each ticker with positive trailing 200-day return, inverse-volatility weighted (63d) to 10% target volatility, else three-month bills.
- **Result:** 2005–2026, +4.9% a year net, Sharpe +0.40, max drawdown -27.4%; candidate.

## Thesis

This two-asset baseline isolates how much of the all-weather triad's risk reduction comes from intermediate Treasuries alone without gold ([GOOG](../../docs/tickers/GOOG.md)). Inverse-volatility weighting equalizes risk contributions between `GOOG` and `VGIT` while the 200-day trend filter exits simultaneous equity-bond selloffs (Moreira and Muir, 2017).

## Result

Across 5,406 bars (2005-07-05 to 2026-12-29), the pair earns +4.87% a year net at 8.28% volatility (Sharpe +0.40, Sortino +0.58, max drawdown -27.44% versus -65.29% for 1/N). It passes DSR (0.967) at 0.145 market beta (`R^2 = 0.162`) and posts +0.73 post-2015 out-of-sample Sharpe, but trails the gold-augmented triad by 0.24 Sharpe points and misses StepM.
