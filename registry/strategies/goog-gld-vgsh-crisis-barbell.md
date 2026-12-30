# GOOG, GLD, and VGSH ultra-defensive crisis barbell

## In brief

- **Claim:** Pairing `GOOG` with zero-correlation gold (`GLD`) and short-term Treasuries (`VGSH`) achieves positive risk-adjusted return at ultra-low equity beta and shallow drawdowns.
- **Rule:** Monthly hold each ticker with positive trailing 200-day return, inverse-volatility weighted (63d) to 10% target volatility, else three-month bills.
- **Result:** 2005–2026, +6.1% a year net, Sharpe +0.56, max drawdown -20.2%; candidate.

## Thesis

Alphabet's platform bottleneck compounds cash flows in calm expansions (Armstrong, 2006) but suffers sharp stress losses (-0.475%/day in Condition 3; [GOOG](../../docs/tickers/GOOG.md)). Inverse-volatility weighting naturally allocates the largest notional share to `VGSH` and `GLD`, capping equity beta while retaining upside from `GOOG` uptrends.

## Result

Across 5,406 bars (2005-07-05 to 2026-12-29), the barbell returns +6.13% a year net at 8.12% volatility (Sharpe +0.56, Sortino +0.83, max drawdown -20.16% versus -41.86% for 1/N and -65.29% for `GOOG` alone). It passes DSR (0.995) with the lowest positive-Sharpe equity beta in the `goog-*` suite (0.112, `R^2 = 0.113`) and +3.16% ± 1.67% FF5+Momentum alpha, though it misses StepM.
