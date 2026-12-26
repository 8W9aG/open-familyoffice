## In brief

- **Claim:** Switching monthly between high-beta industrial `GEV` and long-duration Treasuries `TLT` hedges cyclical equity drawdowns during growth slowdowns (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `GEV` or `TLT` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** +2.50%/yr, Sharpe +0.120, DD -28.62%, DSR 0.720 over 5,930 days; rejected.

## Thesis

`GEV` has near-zero daily correlation with US bonds (`−0.019` with `AGG`), suggesting long-duration Treasuries (`TLT`) could serve as a crisis ballast during industrial drawdowns. Monthly dual momentum tests whether rotating between `GEV` and `TLT` survives both falling-rate and rising-rate regimes.

## Result

From `2003-06-03` to `2026-12-24` (5,930 trading days), `gev-tlt-power-duration-switch` returned +2.50%/yr at 10.52% volatility (Sharpe +0.120, Sortino +0.171, max drawdown −28.62%, DSR 0.720), earning a `rejected` verdict. Across 23 trades (57.0% time in market), it cut `1/N`'s −48.88% drawdown by 20.3 percentage points but failed DSR (0.720 vs 0.95), StepM, and `excess after costs and tax`, trailing `1/N` Sharpe full-sample (+0.120 vs +0.393) and post-2013 OOS (+0.369 vs +0.607).

## Caveats

- Pre-2024 history is entirely `TLT`, whose 2020–2026 duration bear market eroded cumulative returns.
- `TLT` lacks HMRC reporting-fund status, compounding UK after-tax drag on realized gains.
