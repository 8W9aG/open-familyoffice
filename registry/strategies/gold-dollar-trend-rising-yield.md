# Gold, or the dollar when gold falls and the dollar and the US yield rise

Draw `draw-1227015046`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-long-dollar`. This thesis is committed before any test.

## In brief

- **Claim:** A rising dollar and falling gold are worth trading only when the US two-year yield also rises.
- **Rule:** Each week, hold GLD, but short EURUSD when the dollar index and the two-year yield are above their 126-day means and GLD is not.
- **Result:** Sharpe +0.60 against GLD's +0.53 from 2005 to 2026, with a drawdown of 53% against 46%; candidate.

## What failed in `gold-dollar-trend-long-dollar`

`gold-dollar-trend-long-dollar` holds `GLD` each week, unless the ICE US Dollar Index is at or above its 126-bar mean and `GLD` is at or below its own. Then it is short `EURUSD`. Its record (2005 to 2026) is a candidate with a Sharpe ratio of +0.58, against +0.53 for `GLD`. Its thesis was refuted, and its write-up found these faults:

- **The dollar leg only matched the gold that it replaced.** Over 292 weeks in the dollar regime, short `EURUSD` with its bills beat `GLD` by 0.7 bps a week before costs (t = 0.03).
- **Gold often recovered in those weeks.** From 2016 to 2021, `GLD` rose by 40.5 bps a week in the regime, and the rule missed it.
- **It never checked its own mechanism.** The thesis said that a rising dollar and falling gold show US money getting tighter. The rule reads no interest rate, so it also shorts the euro when the dollar rises for another reason, such as a flight to safety while US yields fall.

Two later revisions changed which currencies the dollar leg shorts, and neither beat the euro alone. This revision changes when the rule leaves gold, not what it holds then.

## The claim

The dollar regime is worth trading only when the US two-year Treasury yield is also in an uptrend. In those weeks, short `EURUSD` earns more than `GLD`. In the other weeks of the regime, `GLD` earns more than short `EURUSD`, so the rule keeps its gold.

## The mechanism

- **The two-year yield shows expected Fed policy.** When it rises, holders of dollars expect to earn more, and gold pays no coupon. So a rising yield gives a reason for both trends to continue.
- **When the yield falls, the reason is gone.** The dollar can then rise because investors want safety, or because other economies are weak. Falling yields lower the cost of holding gold, so gold's fall is more likely to reverse.
- **Who loses:** holders of euros and of gold, and hedgers, who adjust late to a US tightening cycle.

**The evidence against it in this registry.** Rules that leave gold when a yield rises are mixed. `gold-real-yield` and `gold-real-yield-12m` are rejected, and only the rules that wait for a sharp rise, such as `gold-real-yield-shock-exit`, are candidates. Trend rules on the currency majors mostly fail: `fx-majors-tsmom` and `fx-majors-tsmom-confirmed` are rejected. The change acts only in part of a regime that covers about a quarter of the time, so the whole strategy can move only a little. The prior is weak.

**Hindsight.** The parent's table of the regime by span was known before this thesis. So was the public history of the Fed: yields rose from 2015 to 2018 and in 2022 and 2023, and fell in 2019 and 2020. I haven't looked at how either leg did when split by the yield. This is the family's seventh trial, and the DSR counts all seven.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It finds trends in currencies and commodities. Its sample ends in 2009, and it was published in 2012. It is the main source, as in the parent.
- `docs/literature/time-series-momentum-is-it-there.md` reviews the paper that disputes this evidence.

No source tests this exact rule. The yield condition is this project's own idea, from the parent's mechanism.

## What the dependency graph says

Section 4 of the reports on `GLD` and `EURUSD` says that the latest build has no usable edge into either ticker. So the rule rests on no edge, and sets no `edges`. It takes no idea from those reports.

## The exact rule

- **Tickers:** `GLD` and `EURUSD`, from Yahoo Finance.
- **Series:** the ICE US Dollar Index (`DX-Y.NYB`, daily closes) and FRED's two-year Treasury yield (`DGS2`, daily).
- **Horizon:** weekly, on daily bars.
- **The tightening regime:** the dollar index is at or above its 126-bar mean, `GLD` is at or below its own, and the two-year yield is above its own.
- **Position:** 100% short `EURUSD` in the tightening regime, else 100% long `GLD`. Nothing is borrowed. The cash earns the bill rate.
- **Parameters:** `window: 126`, the parent's value, for all three means. It isn't tuned. `one` and `half` only identify the ticker and give its side, as in the parent.
- **Benchmark:** `GLD` bought and held, as in the parent.

Each ticker reads the regime on its own bars, as in the parent. In a week when the two readings differ, the book can hold half in each or nothing.

## The result expected, and what refutes it

The comparisons use each member's record from the same family run. Expected: a Sharpe ratio above those of `GLD` and the parent, a mean excess over `GLD` above 0, and a DSR of at least 0.95 over seven trials.

The thesis is refuted if any of these is true:

- The net Sharpe ratio isn't above that of `GLD`.
- The net Sharpe ratio isn't above that of `gold-dollar-trend-long-dollar`. Then the yield condition didn't help.
- The mean excess over `GLD` is 0 or less.
- In the periods when this rule holds gold and the parent is short the euro, `GLD` earns no more than the parent does.

## The result

The test: `scripts/backtest.py gold-dollar-trend-rising-yield --family`, on Yahoo Finance's daily closes and FRED's yield from 2005-05-17 to 2026-12-24 (6,464 periods), rebalanced weekly. The spec ran as the thesis states it, with no change.

**Verdict label: candidate.** The DSR is 0.984 against the level of 0.95, over seven trials. Gold's own return earns most of that ratio. Three checks on the edge or the risk fail:

- **StepM** doesn't reject zero alpha.
- **Excess after costs and tax:** the monthly Sharpe ratio is above that of `GLD` by 0.024, with a one-sided p of 0.26.
- **Maximum drawdown:** 52.7%, over the cap of 50%.

| Metric | This strategy | `gold-dollar-trend-long-dollar` | `GLD` bought and held |
| --- | --- | --- | --- |
| A year | +10.9% | +10.2% | +10.1% |
| Volatility | 17.4% | 16.3% | 18.5% |
| Sharpe ratio | +0.598 | +0.585 | +0.529 |
| Max drawdown | −52.7% | −43.5% | −45.6% |
| Costs, summed, of capital | 53.2% | 45.6% | none |
| DSR, over seven trials | 0.984 | 0.982 | none |

The harness has no tax rules for short positions, so both strategies are before tax. All the columns come from the same family run.

**The periods that the condition changed.** This is a separate calculation on the two records' daily series, after costs. It uses the 413 periods in which the two strategies differ by more than 1 bp. In them, this strategy holds gold and the parent is short the euro, or one of the two is switching. The returns are in bps a period.

| Span | Periods | `GLD` | The parent | `GLD` less the parent |
| --- | --- | --- | --- | --- |
| 2005 to 2009 | 113 | +12.57 | +3.74 | +8.83 (t = +0.29) |
| 2010 to 2015 | 241 | −2.06 | 0.00 | −2.06 (t = −0.26) |
| 2016 to 2021 | 59 | +25.59 | −7.33 | +32.92 (t = +1.83) |
| 2022 to 2026 | 0 | none | none | none |
| 2005 to 2026 | 413 | +5.89 | −0.02 | +5.92 (t = +0.59) |

- **One day makes the gain.** On 2008-09-17, two days after Lehman Brothers failed, this strategy beat the parent by 1,264 bps. Without that day, the ratio of its mean daily return to its standard deviation is 0.0382, below the parent's 0.0393. With it, the ratios are 0.0395 and 0.0391.
- **The whole gain over the parent is noise.** It is +0.30 bps a period, with a t-statistic of +0.47.
- **The condition did nothing after 2021.** The two strategies held the same position in every period from 2022 to 2026.
- **It made the largest loss worse.** From 2010 to 2015, it kept gold in many weeks of gold's long fall. The drawdown ran from October 2012 to September 2015, and is 9 points deeper than the parent's.

**In the tightening regime,** both strategies are short the euro for 1,374 periods. This strategy earned +2.33 bps a period there, against +1.02 for `GLD`. The gap has a t-statistic of +0.42, so the first half of the claim isn't shown either.

**After the source.** After the end of the sample of Moskowitz, Ooi and Pedersen (2009-12-31), the Sharpe ratio is +0.554 against +0.488 for `GLD`, and the mean excess is +0.000011 a period. So the edge has the expected sign after that date, but it is very small.

**The thesis isn't refuted by its four conditions, and it isn't supported.** The Sharpe ratio is above those of `GLD` and the parent, the mean excess over `GLD` is +0.000020 a period, and `GLD` beat the parent in the periods that changed. Each margin is within the error, and the margin over the parent rests on one day. The conditions were too weak: they asked only for the sign of each gap, not for its size against the error.

## The family

The family was rerun, because this run is its seventh trial. No verdict changed. `gold-dollar-trend` (DSR 0.858) and `gold-dollar-trend-12m` (DSR 0.886) stay rejected. `gold-dollar-trend-dxy` (0.961), `gold-dollar-trend-long-dollar` (0.982), `gold-dollar-trend-dollar-basket` (0.972) and `gold-dollar-trend-falling-currencies` (0.973) stay candidates.

## What it did without

- **Tax on the short position.**
- **The euro's side of the rate gap.** The rule reads only the US yield. A daily two-year euro yield would show whether US money tightens relative to the euro area, which is what the mechanism needs.
- **A long sample.** `GLD` starts in November 2004, so the condition changed only 413 periods, in a few episodes.

## Literature issues opened

None. Moskowitz, Ooi and Pedersen (2012) is reviewed in `docs/literature/`, and the yield condition cites no paper.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +10.94% | +10.92% |
| Sharpe ratio, net | +0.598 | +0.597 |
| Maximum drawdown | -52.7% | -52.7% |
| Costs, of capital | 53.2% | 54.5% |
| Deflated Sharpe ratio | 0.984 | 0.984 |

The verdict does not change.
