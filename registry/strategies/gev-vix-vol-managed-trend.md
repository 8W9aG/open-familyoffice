## In brief

- **Claim:** Scaling standalone `GEV` exposure by 63-day realized volatility when its 126-day trend is positive and `VIXCLS` stays below 25 tames single-stock spinco variance (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `GEV` scaled to 25% target vol when 126-day return is positive and `VIXCLS < 25`; else bills.
- **Result:** +29.43%/yr, Sharpe +1.067, DD -18.43%, DSR 0.944 over 561 days; rejected.

## Thesis

`GEV` exhibits 54.31% annualized volatility, positive volatility clustering (0.105 lag-1 absolute autocorrelation), and a 41.67% H2 2026 drawdown. Applying Moreira and Muir's (2017) volatility management with a `VIXCLS` turbulence gate directly to `GEV` tests whether standalone risk scaling survives statistical scrutiny on a 2.7-year spin-off history.

## Result

From `2024-10-01` to `2026-12-24` (561 trading days), `gev-vix-vol-managed-trend` returned +29.43%/yr at 25.53% volatility (Sharpe +1.067, Sortino +1.600, max drawdown −18.43%, DSR 0.944), earning a `rejected` verdict. Across 6 trades (85.0% time in market), it cut buy-and-hold `GEV`'s −41.67% drawdown by more than half (−23.2 pp), yet trailed buy-and-hold Sharpe (+1.067 vs +1.225) and missed the 0.95 DSR bar by 0.006 because 561 trading days provide insufficient statistical power.

## Caveats

- Only 561 active trading days (27 months) exist after the 126-day warmup, making standalone `GEV` backtests statistically underpowered.
- Fails DSR (0.944 vs 0.95), StepM, `excess after costs and tax`, and exposure null (`p = 0.543`).
