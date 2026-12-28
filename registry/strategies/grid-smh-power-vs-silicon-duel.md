# GRID versus SMH power-and-silicon duel

## In brief

- **Claim:** Switching between physical power-grid infrastructure `GRID` and AI semiconductors `SMH` captures alternating capex leadership (Sadorsky, 2012; Antonacci, 2014).
- **Rule:** Each month hold the stronger of `GRID` or `SMH` by 126-day return when 200-day return exceeds zero, at 15% target volatility, else T-bills.
- **Result:** +6.54%/yr net, Sharpe +0.43, max drawdown -28.5% versus 1/N Sharpe +0.46 over 2001–2026; candidate.

## Thesis

Clean-energy and grid-equipment stocks co-move with technology capex cycles while diverging when power-grid bottlenecks or chip inventories shift (Sadorsky, 2012; `docs/tickers/GRID.md`). Monthly dual momentum tests whether rotating between `GRID` and `SMH` beats `1/N`.

## Result

Over `6,471` trading days (`2001-04-03` to `2026-12-24`), this duel earned `candidate` status with `+6.54%/yr` net, `13.56%` volatility, a `+0.431` net Sharpe ratio (beating `1/N`'s `+0.406`), and a `-28.51%` drawdown (versus `-72.98%` for `1/N`). It passed DSR (`0.986`) and trading speed (`9%` cost drag), with `+1.59% ± 2.05%` FF5+Mom alpha (`37.4%` $R^2$), while failing StepM and the shared pool (`null p = 0.704`). Over `GRID`'s live era (`2009-11-17` to `2026-12-24`), it returned `+8.69%/yr` at `15.24%` volatility and `-28.51%` drawdown.
