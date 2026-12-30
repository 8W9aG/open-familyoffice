# GOOG, GLD, and VGIT all-weather risk-parity triad

## In brief

- **Claim:** Combining `GOOG`, gold (`GLD`), and intermediate Treasuries (`VGIT`) under trend-filtered inverse-volatility sizing delivers strong Sharpe at roughly 0.12 market beta.
- **Rule:** Monthly hold each ticker with positive trailing 200-day return, inverse-volatility weighted (63d) to 10% target volatility, else three-month bills.
- **Result:** 2005–2026, +7.1% a year net, Sharpe +0.64, max drawdown -20.2%; candidate.

## Thesis

`GOOG` exhibits near-zero daily correlation with both bonds (0.023 with `AGG`) and gold (0.036 with `GLD`; [GOOG](../../docs/tickers/GOOG.md)). Adding intermediate duration via `VGIT` captures Treasury carry and recession convexity during equity selloffs, while the 200-day trend gate exits `VGIT` during 2022-style inflation shocks (Moreira and Muir, 2017).

## Result

Across 5,406 bars (2005-07-05 to 2026-12-29), the triad returns +7.13% a year net at 8.71% volatility (Sharpe +0.64, Sortino +0.94, max drawdown -20.16% versus -41.86% for 1/N). It passes DSR (0.999) at 0.120 market beta (`R^2 = 0.121`), earns +4.01% ± 1.75% FF5+Momentum alpha, and beats 1/N post-2015 out of sample (+0.87 versus +0.82 Sharpe), though it misses StepM.
