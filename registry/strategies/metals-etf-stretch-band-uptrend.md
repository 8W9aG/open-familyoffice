# Metal ETFs held from a stretch below their mean to its return, in an uptrend only

Draw `draw-1212022545`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-weekly-shock-uptrend`. It is the fourth trial of the family `metals-etf-weekly-reversal`. This thesis was written before any test.

## In brief

- **Claim:** A metal ETF in an uptrend, stretched far below its 20-day mean, returns to that mean by enough to pay for the trade.
- **Rule:** Each week, hold equally each of GLD, SLV and DBB above its 200-day mean from a stretch 1.5 standard deviations below its 20-day mean until it is back at the mean, else bills.
- **Result:** Sharpe +0.04 against buy and hold's +0.35 from 2005 to 2026, with a drawdown of 33% against 57%; rejected.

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

## The result

The test: `scripts/backtest.py metals-etf-stretch-band-uptrend`, on Yahoo's daily prices from 2005-09-07 to 2026-12-11 (5,350 periods), with idle cash at the three-month bill rate and UK tax. GLD trades from 2004, SLV from 2006 and DBB from 2007.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.168 against the level 0.95, over the family's 4 trials. StepM doesn't reject a zero alpha, and the mean excess over the benchmark after costs and tax is −0.041% a period.

| Metric | Strategy, net | `metals-etf-weekly-shock-uptrend`, net (rerun) | Buy and hold | 1/N |
| --- | --- | --- | --- | --- |
| Total | +49.0% | +19.4% | +343.4% | |
| A year | +1.9% | +0.8% | +7.3% | +6.7% |
| Volatility | 11.3% | 7.9% | 22.0% | |
| Sharpe ratio | +0.06 | −0.08 | +0.35 | +0.33 |
| Max drawdown | −32.9% | −36.1% | −56.9% | −55.9% |

Bills returned 1.8% a year over the same span, so the strategy, at +1.9% a year, earned about as much as bills, and a little more. It held a metal 22.3% of the time, against the shock unit's 7.1% and the uptrend unit's 40.9%. Its costs came to 69.6% of capital, about 3.3% a year, against the shock unit's 33.1% and the uptrend unit's 109.9%. The harness reports that the costs take 54% of its Sharpe ratio before costs, over Carver's limit of a third.

In its 1,193 weeks in the market, the strategy earned +0.032% a period against the benchmark's +0.031% in those weeks. That excess is very small, but it is the first in the family that is not below the benchmark in its weeks in the market: the shock unit's was −0.056% a period. The in-market PSR is 0.77, under the pool's 0.95, and the exposure null puts it at the 34th percentile of random holdings with the same exposure, so the timing is not distinct from chance.

**After the source.** The `after the source` check splits at Kang, Rouwenhorst and Tang's sample end, 1 November 2014. Before it, over 2,305 periods, the Sharpe ratio is +0.04 against the benchmark's +0.37. After it, over 3,045 periods, it is +0.39 against +0.49. As in the shock unit, the rule did better after the source's sample end than before it, but under the benchmark in both spans.

**The thesis held only at its limit.** Holding to the reversion did what the thesis expected on the way: the unit held a metal 22% of the time, inside the 10% to 25% expected, and its return before costs, about 5% a year, is the largest in the family. The return after costs, +1.9% a year, is above bills' 1.8% by less than 0.1% a year, so the refutation, a return at or below bills, is missed by a margin that no test could tell from zero. The claim that the reversion pays for the trade is not shown. The costs are still too large for the edge, and the rule holds bills most of the time, so it earns much less than 1/N.

The rerun of the family updated the records of `metals-etf-weekly-reversal`, `metals-etf-weekly-reversal-uptrend` and `metals-etf-weekly-shock-uptrend` to count 4 trials. Their verdicts stay rejected.

## What it did without

- **Copper.** DBB, a base metals fund, stands in for copper futures, as in the family.
- **A quoted spread.** The ETFs' spreads are estimated from daily ranges for most of the sample (#1175). The costs take 54% of the Sharpe ratio before costs, so a better cost estimate matters more here than in any earlier member. A history of quoted spreads is under `wanted` in the spec.
- **A daily exit.** The strategy acts once a week, so a position that gets back to its mean on a Tuesday is held to the next week's start. A daily horizon would close it nearer the mean, but would cost more trades.

## Literature issues opened

None. Kang, Rouwenhorst and Tang (2020) is open as #1107, and Connors and Alvarez as #1772. Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.48% | +1.65% |
| Sharpe ratio, net | +0.025 | +0.038 |
| Maximum drawdown | -33.4% | -33.4% |
| Costs, of capital | 76.6% | 72.1% |
| Deflated Sharpe ratio | 0.064 | 0.073 |

The verdict does not change.
