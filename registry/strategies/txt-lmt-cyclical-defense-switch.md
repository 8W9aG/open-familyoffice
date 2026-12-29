# TXT versus LMT cyclical-defense regime switch

## In brief

- **Claim:** Rotating between high-beta cyclical `TXT` and low-beta sovereign prime `LMT` captures aviation booms while sheltering in defense backlogs during downturns.
- **Rule:** Monthly, hold the stronger of `TXT` or `LMT` by 126-day return when its 200-day return is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net +6.50%/yr, Sharpe +0.19, max drawdown -46.0%; rejected.

## Thesis

Grounded in Belo, Gala, and Li (2013), Antonacci (2014), and [TXT.md](../../docs/tickers/TXT.md) (`data_through: 2026-12-28`). `TXT` (beta 1.22) and `LMT` (beta 0.54) sit at opposite ends of the aerospace-defense cyclicality spectrum.

## Result

Over 1962-11-02 to 2026-12-28 (16,143 bars), net return was +6.50%/yr at 18.14% volatility (Sharpe +0.190, Sortino +0.276, max drawdown -45.96%) versus +7.88%/yr (Sharpe +0.242, max drawdown -94.75%) for 1/N buy-and-hold. Although it cut max drawdown by 49 percentage points, post-2013 out-of-sample Sharpe lagged 1/N (+0.407 vs. +0.678), FF5+Mom alpha was -3.34% ± 2.00%/yr, and it failed both DSR and StepM.
