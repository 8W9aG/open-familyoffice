# TSSI versus GLD microcap and gold barbell

## In brief

- **Claim:** Pairing zero-correlation `TSSI` (0.015 daily correlation with `GLD`) with gold via dual momentum cuts tail losses while keeping upside.
- **Rule:** Monthly, hold the stronger of `TSSI` or `GLD` by 126-day return when 200-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +3.61%/yr, Sharpe +0.21, max drawdown -50.2%; rejected.

## Thesis

Grounded in Antonacci (2014), Dhaliwal et al. (2016), and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). `TSSI` and `GLD` exhibit 0.015 daily return correlation, motivating a dual-momentum barbell between a high-beta supplier and a monetary hedge.

## Result

Over 2005-10-04 to 2026-12-28 (5,341 bars), net return was +3.61%/yr at 14.21% volatility (Sharpe +0.206, Sortino +0.297, max drawdown -50.22%) versus +10.18%/yr (Sharpe +0.505, max drawdown -83.33%) for 1/N buy-and-hold. `TSSI`'s sporadic 200%-vol OTC spikes repeatedly pulled the 126-day relative-momentum selector out of steady `GLD` right before `TSSI` mean-reverted, failing DSR, StepM, and OOS (+0.307 vs. +0.756 Sharpe; `rejected`).
