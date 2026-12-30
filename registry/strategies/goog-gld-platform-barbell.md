# GOOG and GLD digital-platform and gold barbell

## In brief

- **Claim:** A two-asset trend-filtered barbell pairing `GOOG` with zero-correlation gold (`GLD`) captures high risk-adjusted return at roughly one-quarter market beta.
- **Rule:** Monthly hold each ticker with positive trailing 200-day return, inverse-volatility weighted (63d) to 14% target volatility, else three-month bills.
- **Result:** 2005–2026, +11.2% a year net, Sharpe +0.73, max drawdown -27.6%; candidate.

## Thesis

`GOOG` and `GLD` share a 0.036 daily correlation across 5,561 overlapping sessions ([GOOG](../../docs/tickers/GOOG.md)). Pairing Alphabet's search-auction compounding (Edelman, Ostrovsky, and Schwarz, 2007) with physical gold creates a pure two-sleeve growth-and-inflation barbell without bond-duration drag.

## Result

Across 5,406 bars (2005-07-05 to 2026-12-29), the barbell earns +11.17% a year net at 13.57% volatility (Sharpe +0.73, Sortino +1.06, max drawdown -27.59% versus -41.86% for 1/N). It passes both DSR (1.000) and StepM, delivers +6.67% ± 2.60% annualized FF5+Momentum alpha at a 0.260 market beta (`R^2 = 0.185`), and outperforms 1/N post-2009 out of sample (+0.83 versus +0.78 Sharpe).
