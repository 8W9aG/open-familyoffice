## In brief

- **Claim:** Scaling `SPYD` by volatility and exiting when `VIXCLS` reaches 25 avoids dividend-cut crash regimes (Moreira and Muir, 2017; Michaely, Thaler, and Womack, 1995).
- **Rule:** Weekly, hold `SPYD` at 15% target vol when its 126-day return is positive and `fred.VIXCLS` is below 25, else bills.
- **Result:** +1.04%/yr, Sharpe −0.088, DD −34.53%, DSR 0.387 over 2,678 days; rejected.

## Thesis

`SPYD` exhibits strong volatility clustering (0.440 lag-1 absolute-return autocorrelation) and negative average daily returns in turbulent `VIXCLS` regimes. Exiting into bills whenever 126-day momentum turns negative or `VIXCLS` hits 25 tests whether avoiding crash regimes improves risk-adjusted returns over buy-and-hold `SPYD`.

## Result

From `2016-05-03` to `2026-12-24` (2,678 trading days), `spyd-vix-vol-managed-trend` returned +1.04%/yr at 9.86% volatility (Sharpe −0.088, Sortino −0.119, max drawdown −34.53%, DSR 0.387), earning a `rejected` verdict. Across 41 trades (61.8% time in market), it trailed buy-and-hold `SPYD` catastrophically on return (+1.04% vs. +7.83%/yr) and Sharpe (−0.088 vs. +0.387) while still suffering a −34.53% drawdown.

## Caveats

- `SPYD` delivers much of its post-crash recovery on sharp high-VIX relief rallies (such as +11.32% on 2020-03-24 and +10.18% on 2020-11-09), so a hard `VIXCLS < 25` gate exits after the crash and misses the rebound.
- Spending 38.2% of days in bills forfeits `SPYD`'s ~4.5% dividend compounding engine while incurring 41 round-trip switches.
