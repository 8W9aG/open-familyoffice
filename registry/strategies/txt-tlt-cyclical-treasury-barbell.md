# TXT versus TLT cyclical-equity and Treasury barbell

## In brief

- **Claim:** Switching monthly between cyclical `TXT` and long-duration Treasuries (`TLT`) protects against deflationary recessions while capturing industrial expansions.
- **Rule:** Monthly, hold the stronger of `TXT` or `TLT` by 126-day return when its 200-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +4.62%/yr, Sharpe +0.08, max drawdown -37.9%; rejected.

## Thesis

Grounded in Gomes, Kogan, and Yogo (2009), Antonacci (2014), and [TXT.md](../../docs/tickers/TXT.md) (`data_through: 2026-12-28`). Long-duration Treasuries rally during deflationary crashes like 2008–2009 when business-jet demand collapses.

## Result

Over 1974-01-03 to 2026-12-28 (13,358 bars), net return was +4.62%/yr at 13.86% volatility (Sharpe +0.076, Sortino +0.107, max drawdown -37.93%) versus +8.12%/yr (Sharpe +0.256, max drawdown -71.97%) for 1/N buy-and-hold. Post-2013 out-of-sample Sharpe trailed 1/N (+0.303 vs. +0.388) as the 2022–2023 bond bear market punished `TLT` switches. It failed both DSR and StepM.
