# Hold crude oil while its stocks are low and its price has risen over a year

Draw `draw-1209013018`: a revise draw for a weekly strategy in the commodities market. It revises `crude-stocks-yoy-uso-weekly`, and it is a new trial in the family of `crude-draw-uso-weekly`. This thesis was written before any test.

## In brief

- **Claim:** USO pays a premium while US crude stocks are low, but only if its price has also risen over a year.
- **Rule:** Each week, hold USO while crude stocks are below their level 52 reports before and USO's 252-day return is positive, else bills.
- **Result:** Sharpe -0.10 against USO's -0.00 from 2007 to 2026, with a drawdown of 75% against 98%; rejected.

## What failed in the unit it revises

`crude-stocks-yoy-uso-weekly` held USO while US commercial crude stocks were below their level 52 reports before. It was rejected: Sharpe −0.31 against USO's +0.02. Its write-up names two faults:

- **The level alone was a poor signal.** USO fell 11.9% a year on the days that the rule held it, and rose 14.9% a year on the other days.
- **It held USO into a crash.** Stocks were below the year before for most of 2014, and the rule stayed in USO through the fall of late 2014.

The rule read one noisy measure of scarcity. US stocks can be low while oil is plentiful elsewhere, or while demand falls. This revision keeps the inventory signal and asks the price to confirm it.

## The claim

Low US crude stocks mark a period when USO pays a premium only if USO's price has also risen over the last 12 months. A rule that holds USO only when both are true, and bills otherwise, beats USO bought and held after costs.

## The mechanism

The Theory of Storage says that a long futures position earns a larger premium when inventories are low. Gorton, Hayashi and Rouwenhorst write that "the level of inventories is a noisy measure of the true state of inventories because of demand shocks". They use price signals, such as the return over the 12 months before, as other measures of that state. When true inventories are low, past returns tend to be high.

So the two signals measure one state with different errors. When stocks are low and the price has fallen over a year, the price says that oil isn't scarce. That was the case in late 2014, and the rule then holds bills. The losers are the hedgers who pay for insurance while oil is scarce.

USO's own return is a fair price signal here, because it includes the roll. A fund that rolls front months loses in contango, so its 12-month return is lower when the curve says that oil is plentiful.

## The sources

Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2012). *The Fundamentals of Commodity Futures Returns.* Hitotsubashi ICS-FS Working Paper FS-2012-E-002, version of January 2012. The sample is 31 commodity futures from January 1971 to December 2010. The last excess return runs to the end of January 2011, so the spec gives the sample end as 2011-01-31, and the publication as 2012.

- Portfolios with low inventories earned 8.93% a year over cash, and those with high inventories 2.03% (Table 5).
- Portfolios with high returns over the prior 12 months beat those with low returns by 11.94% a year (t = 4.40, Table 7).

The paper sorts many commodities against each other on one signal at a time. It doesn't test the two signals together, and it doesn't time one commodity. Both steps are this unit's own. Issue #1486 asks for a full review.

## The exact rule

- Ticker: USO.
- Stocks: the `stocks` field of `macro-calendar`'s `wpsr.crude`, the last release visible when the rule acts, is below the same field 52 releases before. This is the earlier unit's signal, unchanged.
- Price: USO's return over its last 252 daily bars is above zero.
- Sizing: hold USO fully when both are true, else bills. Rebalance weekly.
- Parameters: `year: 52` (releases), `lookback: 252` (trading days, the paper's 12 months) and `zero: 0`. They are set here, before the test, and not tuned.
- Family: `crude-draw-uso-weekly`.
- Benchmark: USO bought and held.

**Hindsight.** The price condition was chosen after the earlier unit's loss in 2014 was known, on the same data. The family's trial count covers part of that, not all of it. An improvement over the earlier unit in 2014 is therefore no evidence for the claim.

## The result expected, and what refutes it

Expected: the rule is in USO for about a quarter of the time, mostly in 2018, 2021 and 2022. Its drawdown is far smaller than the 78% of the earlier unit, and its Sharpe ratio is above USO's. The trend lags, so it still gives back part of each rise.

Refuted if its mean excess return over USO after costs is at or below zero, or if its mean return after costs is at or below the bill rate. The harness's deflated Sharpe ratio, over the family's three trials, decides the verdict label.

## The result

The test: `scripts/backtest.py crude-stocks-momentum-uso-weekly --family`, on Yahoo's daily prices of USO from 2012-08-07 to 2026-12-08 (3,605 periods), rebalanced weekly, with idle cash at the three-month bill rate and UK tax. The spec was run as the thesis states it, with no other parameters tried.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.221 against the level 0.95, over 3 trials of the family. StepM does not reject a zero alpha. The mean excess over USO is −0.007% a period.

| Metric | This unit, net | `crude-stocks-yoy-uso-weekly`, net | USO bought and held |
| --- | --- | --- | --- |
| Total | −16.5% | −70.7% | −50.3% |
| A year | −1.2% | −8.2% | −4.8% |
| Volatility | 19.0% | 23.1% | 37.5% |
| Sharpe ratio | −0.06 | −0.33 | +0.01 |
| Max drawdown | −48.9% | −78.5% | −94.6% |
| Costs, share of capital | 18.8% | 8.5% | – |
| Time in market | 35.0% | 45.1% | 100% |

Both strategies come from the same rerun, so they share one span. The earlier unit's write-up gives its first run, to 2 December.

**The thesis did not hold.** Both of its refuting conditions came true: the mean excess over USO is below zero, and the rule earned less than bills. It lost less money than USO, because it was in bills for 65% of the time. But its Sharpe ratio is no better than USO's.

The table gives USO's mean return in each state, annualised and before costs. It comes from the records' daily returns. A day counts as held when the strategy's return differs from the bill's.

| State | Days | USO's mean return a year | Standard error |
| --- | --- | --- | --- |
| Stocks low, 12-month return positive (held) | 1,289 | +0.8% | 14.2% |
| Stocks low, 12-month return not positive | 360 | −61.4% | 35.1% |
| Stocks not low | 1,956 | +14.9% | 14.3% |

- **The price condition removed bad days.** The days it left out had a mean of −61.4% a year. That is 1.7 standard errors from zero, and it rests on a few falls. The largest gap is 2014, where this unit lost 2.7% and the earlier one 41.4%. The thesis chose the condition with that loss known, so this gap is no evidence. In 2020 it lost 18.2% against 53.0%, and in 2018 9.2% against 23.1%.
- **The days it kept had no premium.** USO returned about zero on them, and more while stocks were not low. So low stocks still did not mark a time when oil paid more, even with the price in agreement. The standard errors are too large to say that the sign is the other way.
- **The gains came from two years.** It earned 24.6% in 2021 and 39.6% in 2022. It then lost money in each year from 2023 to 2026, and its largest drawdown runs from June 2022 to November 2026. In 2026 it lost 19.0% while USO gained 98.3%.

The expectation that it would be in USO for about a quarter of the time was too low: it was in for 35%. The expected years, 2018, 2021 and 2022, were right, but it also held USO for most of 2024.

**After the source.** The source's sample ends in January 2011, so the whole test is after it. The split's Sharpe ratio, which doesn't subtract the bill rate, is +0.03 against USO's +0.06, and the mean excess is below zero. The edge did not hold out of sample.

**The family's rerun** gives each member 3 trials. Both earlier units stay rejected: `crude-draw-uso-weekly` has a DSR of 0.024, and `crude-stocks-yoy-uso-weekly` 0.035.

## What it did without

- **World stocks.** The rule reads US commercial stocks only. Oil is priced in a world market, and US stocks can fall because exports rise.
- **A cross-section.** The paper sorts 31 commodities against each other. One commodity gives few independent periods of scarcity in 14 years.
- **The curve.** The basis is the paper's most direct price signal, and no free source gives the full WTI curve (#221). USO's 12-month return mixes the roll with the spot price.
- **A quoted spread.** The harness estimates USO's spread from daily ranges (#1175), which may overstate the costs. Costs took 69% of the Sharpe ratio before costs. But USO's mean return on the held days was only +0.8% a year before costs, so a lower spread would not save the thesis.

## Literature issues opened

None. Issue #1486 already asks for a review of Gorton, Hayashi and Rouwenhorst.

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2012-08-07 to 2026-12-15 | 2007-04-17 to 2026-12-24 |
| Return a year, net | -1.81% | -3.05% |
| Sharpe ratio, net | -0.092 | -0.138 |
| Maximum drawdown | -51.4% | -75.9% |
| Benchmark's return a year | -5.25% | -5.46% |
| Benchmark's Sharpe ratio | -0.001 | +0.001 |
| Time in market | 35.1% | 35.2% |
| Deflated Sharpe ratio | 0.204 | 0.149 |

The verdict does not change.

## Rerun with the values as first published (2026-12-27, #1502)

EIA's crude stocks counted the oil on producers' leases until October 2016, and then EIA took it out of the whole history. The first tests read the lower, restated values from the start. `wpsr.crude` now holds each week as its report printed it, and the restated value from the report of 13 October 2016. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.05% | -2.80% |
| Sharpe ratio, net | -0.138 | -0.126 |
| Maximum drawdown | -75.9% | -74.6% |
| Deflated Sharpe ratio | 0.149 | 0.180 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.80% | -2.37% |
| Sharpe ratio, net | -0.126 | -0.104 |
| Maximum drawdown | -74.6% | -74.6% |
| Costs, of capital | 18.3% | 12.0% |
| Deflated Sharpe ratio | 0.180 | 0.216 |

The verdict does not change.
