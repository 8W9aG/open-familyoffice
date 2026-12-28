# GRID steep yield-curve trend

## In brief

- **Claim:** Holding `GRID` only when the 10Y–2Y Treasury curve is positive and price trends up avoids industrial recessions (Estrella and Mishkin, 1998).
- **Rule:** Each month hold `GRID` at 15% target volatility when FRED `T10Y2Y` exceeds zero and 200-day return exceeds zero, else T-bills.
- **Result:** +5.48%/yr net, Sharpe +0.37, max drawdown -30.6% versus buy-and-hold Sharpe +0.55 over 2010–2026; rejected.

## Thesis

Grid-modernization spending relies on long-term industrial and utility financing (`docs/tickers/GRID.md`). Combining a positive yield-curve slope (`T10Y2Y > 0`) with a 200-day trend filter tests whether macro gating improves risk-adjusted returns over buy-and-hold `GRID`.

## Result

Over `4,082` trading days (`2010-10-04` to `2026-12-24`), the rule was `rejected` with `+5.48%/yr` net, `12.71%` volatility, a `+0.373` net Sharpe ratio (trailing buy-and-hold's `+0.551`), and a `-30.55%` drawdown (versus `-40.56%`). It failed DSR (`0.933` against `0.95`), StepM, and excess-over-benchmark tests, with `-0.96% ± 2.51%` FF5+Mom alpha (`34.4%` $R^2$) and `286` volume-capped days during `GRID`'s early low-volume years.
