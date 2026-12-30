## In brief

- **Claim:** Short-term pairs reversion between `LNG` and gas pipeline peer `WMB` yields positive alpha (Gatev, Goetzmann, and Rouwenhorst, 2006).
- **Rule:** Weekly, hold `LNG` at 25% target vol when 126-day `SPY` return is positive and 21-day `LNG` return trails `WMB`; else bills.
- **Result:** +2.30%/yr, Sharpe +0.058, DD −44.6%, DSR 0.630 over 8,169 days; rejected.

## Thesis

Gatev, Goetzmann, and Rouwenhorst (2006) document short-horizon mean reversion between economically linked equities. Because `LNG` and `WMB` both operate U.S. natural gas transport assets, buying `LNG` after 21-day underperformance against `WMB` during broad equity uptrends tests whether the pair reverts.

## Result

From `1994-07-12` to `2026-12-22` (8,168 trading days), `lng-midstream-cointegration-reversion` earned +2.28%/yr at 15.2% volatility (Sharpe +0.057, Sortino +0.08, max drawdown −44.6%, DSR 0.627). That barely matched Treasury bills and failed DSR (0.627 vs. 0.950) and StepM.

## Caveats

- Export-terminal margins and regulatory shocks cause multi-quarter structural divergence from domestic pipelines, turning pairs reversion into catching falling knives.
- Across the same pair, 126-day momentum (`lng-midstream-duopoly-spread`, Sharpe +0.299, candidate) decisively outperformed 21-day reversion.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 3 of 8,168 days change by more than 0.02 points, and the largest change is 0.21 points. The Sharpe ratio goes from +0.057 to +0.058, the return a year stays 2.3%, and the largest drawdown stays 44.6%. The rerun has 8,169 periods, not 8,168, because the store's last bars differ. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
