## In brief

- **Claim:** Switching monthly between `ASML` and `EWN` tests whether Dutch home-market concentration beats broader Netherlands exposure (Froot and Dabora, 1999).
- **Rule:** Monthly, hold the stronger of `{ASML, EWN}` by 126-day return when 200-day return is positive at 20% target vol; else bills.
- **Result:** +8.00%/yr, Sharpe +0.393, DD −40.46%, DSR 0.986 over 7,795 days; candidate.

## Thesis

`ASML` is the largest Dutch equity and reached a +0.878 daily correlation with `EWN` in 2026. Switching monthly between the lithography monopoly and the broader Dutch equity index tests whether concentration pays in bull markets while dampening semiconductor drawdowns.

## Result

From `1996-01-03` to `2026-12-23` (7,795 trading days), `asml-ewn-dutch-location-switch` returned +8.22%/yr at 18.39% volatility (Sharpe +0.404, Sortino +0.583, max drawdown −39.04%, DSR 0.988), earning a `candidate` verdict. Across 20 trades (76.1% in market), it trailed `1/N` (+19.37%/yr, Sharpe +0.591, DD −85.32%) on Sharpe while cutting max drawdown by 46.3 percentage points. The entire history sits post-1995 out-of-sample (Sharpe +0.537 vs +0.650).

## Caveats

- Rising `ASML` index weight inside `EWN` reduced diversification between the two legs in recent years.
- Exposure-null (`p = 0.981`) shows no timing alpha beyond volatility-targeted market exposure.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.40 to +0.39, and the largest drawdown goes from 39.0% to 40.5%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
