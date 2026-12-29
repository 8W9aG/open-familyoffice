# TSSI versus TLT microcap and Treasury barbell

## In brief

- **Claim:** Pairing concentrated supplier `TSSI` with long-duration Treasuries (`TLT`) via dual momentum cushions equity crashes during risk-off regimes.
- **Rule:** Monthly, hold the stronger of `TSSI` or `TLT` by 126-day return when 200-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +1.36%/yr, Sharpe +0.03, max drawdown -41.1%; rejected.

## Thesis

Grounded in Antonacci (2014), Hertzel et al. (2008), and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). Sovereign flight-to-quality should hedge `TSSI`'s 99.54% historical drawdown risk.

## Result

Over 2003-06-03 to 2026-12-28 (5,931 bars), net return was +1.36%/yr at 12.57% volatility (Sharpe +0.030, Sortino +0.044, max drawdown -41.15%) versus +6.49%/yr (Sharpe +0.435, max drawdown -78.91%) for 1/N buy-and-hold. Like the `GLD` barbell, `TSSI`'s extreme OTC volatility repeatedly whipsawed the 126-day relative-momentum selector out of `TLT`, failing DSR, StepM, and OOS (+0.340 vs. +0.707 Sharpe; `rejected`).
