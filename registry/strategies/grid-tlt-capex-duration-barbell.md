# GRID versus TLT capex-and-duration barbell

## In brief

- **Claim:** Switching between cyclical grid equities `GRID` and long-duration Treasuries `TLT` cushions recessions without permanent equity beta (Andonov, Kräussl, and Rauh, 2021; Antonacci, 2014).
- **Rule:** Each month hold the stronger of `GRID` or `TLT` by 126-day return when 200-day return exceeds zero, at 12% target volatility, else T-bills.
- **Result:** +4.06%/yr net, Sharpe +0.26, max drawdown -28.4% versus 1/N Sharpe +0.45 over 2003–2026; rejected.

## Thesis

Because listed infrastructure equities behave like cyclical industrial stocks rather than fixed income (Andonov, Kräussl, and Rauh, 2021), pairing `GRID` with `TLT` tests whether sovereign duration offsets industrial drawdowns across interest-rate regimes (`docs/tickers/GRID.md`).

## Result

Over `5,930` trading days (`2003-06-03` to `2026-12-24`), the barbell was `rejected` with `+4.06%/yr` net, `11.01%` volatility, a `+0.265` net Sharpe ratio (behind `1/N`'s `+0.410`), and a `-28.43%` drawdown (versus `-31.11%` for `1/N`). It failed DSR (`0.901` against `0.95`) and StepM, posting `+1.37% ± 2.19%` FF5+Mom alpha (`8.2%` $R^2$) and `9%` cost drag. Unlike the `GLD` barbell, `TLT`'s post-2020 duration bear market left the defensive sleeve unable to carry returns during inflation shocks.
