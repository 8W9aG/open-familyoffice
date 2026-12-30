## In brief

- **Claim:** Volatility-managed trend filtering cuts `LNG`'s extreme left-tail drawdowns (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `LNG` at 25% target vol when 200-day `LNG` return is positive and `VIXCLS < 30`; else bills.
- **Result:** +10.24%/yr, Sharpe +0.453, DD −52.1%, DSR 0.995 over 8,033 days; candidate.

## Thesis

Moreira and Muir (2017) show that scaling equity exposure inversely to recent volatility improves risk-adjusted returns when volatility clusters. `LNG` exhibits 94.7% full-sample annualized volatility, a 0.177 lag-1 absolute return autocorrelation, and a 98.89% historical drawdown. Requiring a positive 200-day trend and calm `VIXCLS` below 30 steps aside during macro panics and pre-export distress.

## Result

From `1995-01-24` to `2026-12-22` (8,032 trading days), `lng-vix-trend-vol-target` earned +10.25%/yr at 19.8% volatility (Sharpe +0.453, Sortino +0.69, max drawdown −52.1%, DSR 0.995). It is the only strategy in the ten-test `LNG` suite to pass StepM against zero. Post-2015 out-of-sample Sharpe reached +0.540. Buy-and-hold `LNG` returned +11.40%/yr at 82.2% volatility with a −97.8% drawdown.

## Caveats

- Maximum drawdown of −52.1% exceeds the 50% drawdown check by 2.1 percentage points.
- Mean gross exposure of 37.5% trails unlevered buy-and-hold during low-volatility bull markets.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 1 of 8,032 days change by more than 0.02 points, and the largest change is 0.08 points. The Sharpe ratio stays +0.453, the return a year goes from 10.3% to 10.2%, and the largest drawdown stays 52.1%. The rerun has 8,033 periods, not 8,032, because the store's last bars differ. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
