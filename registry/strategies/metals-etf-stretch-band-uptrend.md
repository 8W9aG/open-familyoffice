# Metal ETFs held from a stretch below their mean to its return, in an uptrend only

Draw `draw-1212022545`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-weekly-shock-uptrend`. It is the fourth trial of the family `metals-etf-weekly-reversal`. This thesis was written before any test.

## The claim

A metal ETF that is in an uptrend and stretched far below its recent mean returns to that mean. Holding it from the stretch until it gets back to the mean earns more than bills after costs. The family's earlier rules held a fall for one week and then sold, whether the price had recovered or not. This rule holds until the reversion is complete, so each trade can earn the full rebound for the cost of one round trip.

## What failed before

- `metals-etf-weekly-reversal` held the one of GLD, SLV and DBB that fell most over 5 days. It bought into long bear markets and lost, before costs too.
- `metals-etf-weekly-reversal-uptrend` added a 200-day trend filter. The return before costs became positive, but the rule traded nearly every week, and costs took 127% of the return before costs.
- `metals-etf-weekly-shock-uptrend` bought only z-scores of the 5-day return below −1.5. It held a metal 7.1% of the time and cut costs by 70%, but it also cut the return before costs by 60%. It earned +0.8% a year against bills' 1.8%, Sharpe −0.08, rejected. In its in-market weeks, it earned less than the benchmark.
- All three rules had one fixed hold: one week, then a new choice. A rebound that takes two or three weeks is cut off after the first, and a rebound that comes in the first days pays for a full week of risk after it. Each new choice also costs a trade when the chosen ETF changes. This revision changes the exit: a position closes when the price gets back to its mean, not at the end of the week.

## The mechanism

Short-term reversal is pay for liquidity (Lehmann 1990; Kang, Rouwenhorst and Tang 2020). A seller who must sell fast pushes the price below its value, and the buyer who takes the other side is paid when the price recovers. The trade is complete when the price is back at its value, not after a fixed time. A recent mean is a plain estimate of that value. In a bear market a large fall is more often news than a forced sale, so the 200-day filter skips those, as in the family. The losers are the impatient sellers in a rising market.

The stretch is the price's z-score over its last 20 daily prices: how many standard deviations the price is below its 20-day mean. This puts GLD, SLV and DBB on one scale.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets. *Journal of Finance* 75(1), pp. 377–417. Its working paper's data run from 1994-01-02 to 2014-11-01, as the family's write-ups record. Published in 2020. The run splits at the sample end, 2014-11-01, as the family's did.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work*: buy pullbacks only above the 200-day mean, and sell on the recovery, not after a fixed time. Open as literature issue #1772. It states no dates that could be read, so it gives no split.

## What the dependency graph says

`docs/tickers/GLD.md` section 4 says that the latest build has no usable edge into GLD, and SLV and DBB have no report. GLD's daily return has an autocorrelation of −0.019 at lag 1 and +0.004 at lag 5, against a standard error of 0.013, so a plain linear reversal is weak in GLD. The thesis uses no graph edge. It rests on the stretch and the trend, which a linear autocorrelation does not measure.

## The exact rule

- Tickers: GLD, SLV and DBB, as in the family.
- Stretch: `zscore(price, stretch)` with `stretch` 20 daily prices.
- Position: `band(0 − zscore(price, 20), open 1.5, close 0, window 20)`. The long side opens when the price is more than 1.5 standard deviations below its 20-day mean. It closes when the price is back at or above the mean, or 20 bars after the last bar that was past the open line.
- Hold every ticker whose band is long and whose price is above the mean of its last 200 prices, with equal weights. Hold bills in the rest.
- The strategy acts once a week, as the family does, so it opens and closes positions only at the start of a week.
- Parameters: `open` 1.5 is the family's threshold. `trend` 200 is the family's. `close` 0 is the mean, which the mechanism names. `stretch` 20 (about a month) and `hold` 20 are new. They are not tuned: no other value is tried.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: a metal is held more of the time than the shock unit's 7.1%, perhaps 10% to 25%, with fewer trades for each week in the market than the uptrend unit. The return before costs is larger than the shock unit's, and the mean return after costs is above bills.

Refuted if the mean return after costs is at or below bills' return, which would say that holding to the reversion does not pay for the trade either. It is also rejected, as any unit is, if the deflated Sharpe ratio over the family's four trials is below the harness's level. It holds bills most of the time, so it will very likely earn less than 1/N's return.
