# Hold crude oil while US crude stocks are below a year ago

Draw `draw-1203084300`: a revise draw for a weekly strategy in the commodities market. It revises `crude-draw-uso-weekly`, and it is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** USO earns more while US commercial crude stocks are below their level of a year before.
- **Rule:** Each week, hold USO while EIA's crude stocks are below their level 52 reports before, else bills.
- **Result:** Sharpe -0.26 against USO's -0.04 from 2006 to 2026, with a drawdown of 90% against 98%; rejected.

## What failed in the unit it revises

`crude-draw-uso-weekly` held USO for the week after a report that showed a fall in US commercial crude stocks. It was rejected: Sharpe −0.36 against USO's +0.05, with costs of 45.7% of capital. Its write-up names three faults:

- **The seasonal part.** The raw weekly change mixes the expected seasonal builds and draws with the news.
- **The flips.** The sign of the weekly change flips about every other week, so the rule paid USO's estimated spread many times a year.
- **The speed.** The news in one report is priced within the day, and the rule acts about nine days later.

This revision answers all three. It reads the level of stocks against the same week a year before, which takes out the season. That level moves slowly, so the rule flips seldom. And it doesn't bet on news in one report, which the market prices at once. It bets on a risk premium that changes with the state of inventories, which can last for months.

## The claim

USO earns more while US commercial crude stocks are below their level of a year before than while they are above it. A rule that holds USO only while stocks are below their year-ago level, and holds bills otherwise, beats USO bought and held after costs.

## The mechanism

The Theory of Storage. When inventories are low, holders of physical oil value having it now (a high convenience yield). The futures curve then slopes down (backwardation), and a long futures position earns the roll yield and a larger risk premium. When inventories are high, the curve is in contango, and a fund that rolls front months, such as USO, pays the roll. Gorton, Hayashi and Rouwenhorst find that the futures risk premium varies with the level of inventories. The losers are the hedgers who pay the premium when stocks are scarce, and the passive long holders who pay the roll when stocks are plentiful.

`crude-roll-yield-filter` tested this idea with a proxy, the curve's slope from USO against Yahoo's front month, because the registry had no EIA data then. It was rejected (Sharpe −0.26 against USO's −0.03). It wanted the inventories themselves. This unit reads them.

## The sources

- Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2007). *The Fundamentals of Commodity Futures Returns.* NBER Working Paper 13249, July 2007. Published in *Review of Finance* 17(1), 35–105, in 2013. Its abstract: "Commodity futures risk premiums vary across commodities and over time depending on the level of physical inventories, as predicted by the Theory of Storage". The working paper's sample is "between 1969 and 2006", as `crude-roll-yield-filter`'s write-up quotes it. So its sample end is 2006, and its publication is July 2007. The spec gives the sample end as 2006 and the publication as 2007-07-01. Issue #1486 asks for a full review.

The paper measures inventories as their deviation from a smoothed trend, across 31 commodities. This rule compares a single commodity's stocks with their level 52 reports before. That takes out the season and a slow trend, with no smoothing that would look ahead.

## The exact rule

- Ticker: USO.
- Signal: the `stocks` field of `macro-calendar`'s `wpsr.crude` (US commercial crude excluding the SPR, thousand barrels), the last release visible when the rule acts, and the same field 52 releases before (`lag` counts the series' own values, so about one year back).
- When: stocks are below their level 52 releases before.
- Sizing: hold USO fully when the condition holds, else bills. Rebalance weekly, on Yahoo's weekly bars.
- Parameter: `year: 52` (releases). It is set here, before the test, and not tuned.
- Family: `crude-draw-uso-weekly`.
- Benchmark: USO bought and held.

The report's archive starts on 3 August 2011, so the signal has a value only from about August 2012. The rule holds bills before then.

## The result expected, and what refutes it

Expected: the rule is in USO for long runs of months, such as most of 2017 to 2018 and 2021 to 2022 when stocks fell, and out of it in 2015 to 2016 and early 2020 when stocks built up and the curve was in deep contango. Its costs are much smaller than the unit it revises, and its Sharpe ratio is above USO's.

Refuted if its mean excess return over USO after costs is at or below zero, or if its mean return after costs is at or below the bill rate. The harness's deflated Sharpe ratio, over the family's trials, decides the verdict label. The whole test is after the source's sample end, so it is all out of sample.

## The result

The test: `scripts/backtest.py crude-stocks-yoy-uso-weekly`, on Yahoo's daily prices of USO from 2012-08-07 to 2026-12-02 (3,601 periods), rebalanced weekly, with idle cash at the three-month bill rate and UK tax. The rule reads the report's numbers as `macro-calendar` holds them, each at its release time.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.101 against the level 0.95, over 2 trials of the family. StepM does not reject a zero alpha. Its mean excess over USO is −0.032% a period.

| Metric | Strategy, net | USO bought and held |
| --- | --- | --- |
| Total | −68.9% | −47.3% |
| A year | −7.8% | −4.4% |
| Volatility | 23.1% | 37.5% |
| Sharpe ratio | −0.31 | +0.02 |
| Max drawdown | −78.5% | −94.6% |

It was in USO 45.0% of the time, in long runs: most of 2014, 2018, 2021, 2022, 2024 and 2025, and none of 2015, 2016 and 2019. Costs came to 8.5% of capital, against 45.7% for `crude-draw-uso-weekly`. So the revision fixed the flips. But the harness reports that its return before costs isn't positive.

**The thesis did not hold, and the sign was the other way.** On the days the rule held USO, USO's mean return was −11.9% a year. On the days it held bills, USO's was +14.9% a year. Low stocks against a year before came before falls, not rises. The worst case was 2014: stocks were below the year before for most of the year, and the rule held USO into the crash of late 2014. A likely reason: stocks fall after the price has risen and demand is strong, so a low level marks a price that is already high, and the price then reverts. The futures price had already moved with the inventories, so the level carried no premium that the rule could earn a week later.

**After the source.** The source's sample ends in 2006, so the whole test is after it. After the split, the rule's Sharpe ratio is −0.24 against USO's +0.07, and its mean excess over USO is below zero. So the edge did not hold out of sample.

The family's rerun gives `crude-draw-uso-weekly` 2 trials. Its verdict stays rejected (DSR 0.064).

## What it did without

- **The inventories' trend, as the paper measures it.** The paper uses the deviation of inventories from a smoothed trend. A one-year difference is a cruder measure, and it lags turns by up to a year.
- **The curve.** The paper ties the premium to the basis as well as to the level. USO's own roll is the curve that matters for this fund, and no free source gives the full WTI curve (#221).
- **A short sample.** The report's archive starts in 2011, so the test has about 14 years and few full cycles of inventories.
- **A quoted spread.** No page states USO's spread, so the harness estimates it from daily ranges (#1175). That estimate may overstate the costs, but the return before costs was not positive either.

## Literature issues opened

None. Issue #1486 already asks for a review of Gorton, Hayashi and Rouwenhorst, and issue #1517 for Ye and Karali (2016).

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2012-08-07 to 2026-12-15 | 2006-04-18 to 2026-12-24 |
| Return a year, net | -8.70% | -7.65% |
| Sharpe ratio, net | -0.354 | -0.297 |
| Maximum drawdown | -78.5% | -92.2% |
| Benchmark's return a year | -5.25% | -6.60% |
| Benchmark's Sharpe ratio | -0.001 | -0.041 |
| Time in market | 45.2% | 45.3% |
| Deflated Sharpe ratio | 0.034 | 0.030 |

The verdict does not change.

## Rerun with the values as first published (2026-12-27, #1502)

EIA's crude stocks counted the oil on producers' leases until October 2016, and then EIA took it out of the whole history. The first tests read the lower, restated values from the start. `wpsr.crude` now holds each week as its report printed it, and the restated value from the report of 13 October 2016. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -7.65% | -7.07% |
| Sharpe ratio, net | -0.297 | -0.275 |
| Maximum drawdown | -92.2% | -90.3% |
| Deflated Sharpe ratio | 0.030 | 0.037 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -7.07% | -6.72% |
| Sharpe ratio, net | -0.275 | -0.259 |
| Maximum drawdown | -90.3% | -90.3% |
| Costs, of capital | 14.5% | 12.3% |
| Deflated Sharpe ratio | 0.037 | 0.048 |

The verdict does not change.
