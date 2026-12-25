## In brief

- **Claim:** Filtering `LLY` by positive 200-day trend and calm VIX (< 25) avoids its near-zero returns in turbulent markets (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `LLY` at 18% target vol when its 200-day return is positive and `VIXCLS` is below 25, else bills.
- **Result:** +5.64%/yr, Sharpe +0.258, DD −55.40%, DSR 0.942 over 9,309 days; rejected.

## Thesis

`LLY`'s historical profile shows strong volatility clustering (absolute-return autocorrelation 0.198 at lag 1) and a drop in daily mean return from +0.119% in calm condition 2 to +0.007% in turbulent condition 4. Weekly VIX-capped trend filtering tests whether exiting `LLY` during market stress improves risk-adjusted returns.

## Result

From `1990-01-09` to `2026-12-24` (9,309 trading days), `lly-vix-vol-managed-trend` returned +5.64%/yr at 14.04% volatility (Sharpe +0.258, Sortino +0.375, max drawdown −55.40%, DSR 0.942), earning a `rejected` verdict. It failed DSR, StepM, excess-over-benchmark, and maximum-drawdown checks. Across 104 trades (56.8% time in market), exiting whenever VIX exceeded 25 caused severe whipsaw and missed post-crash recoveries, trailing buy-and-hold `LLY` (+15.13%/yr, Sharpe +0.549, DD −69.30%) by 9.5 percentage points a year. Post-2015 out-of-sample Sharpe was +0.746 vs. +1.080 for buy-and-hold.

## Caveats

- Because `LLY` has low market beta (0.71) and strong idiosyncratic drivers, broad equity VIX spikes frequently trigger false exits during healthy pharma rallies.
- Weekly rebalancing creates 104 trades and substantial realized tax drag compared to low-turnover monthly switches.
