# High-yield bonds, except while a crude oil slump deepens

Draw `draw-1224151200`: a revise draw for a daily strategy in the bonds market. It revises `hyg-crude-oil-slump-exit`. This thesis was written before any test.

## In brief

- **Claim:** HYG loses money while crude oil is in a slump and still falling, because oil and gas companies are a large group of high-yield issuers.
- **Rule:** Each day, hold HYG, except hold bills while WTI is below 80% of its 200-day mean and fell over 21 days.
- **Result:** Sharpe +0.34 against HYG's +0.28 from 2008 to 2026, with a drawdown of 30% against 35%; rejected.

## The claim

HYG (the iShares high-yield corporate bond ETF) loses money while crude oil is far below its recent level and still falling. A rule that holds bills only then, and HYG at all other times, has a higher Sharpe ratio and a smaller largest loss than HYG bought and held, after costs.

## What failed before, and what changes

`hyg-crude-oil-slump-exit` left HYG on each day that oil was below 80% of its 200-day mean. It was rejected, with a Sharpe ratio of +0.19 against HYG's +0.28. HYG made a gain in each of the four long spells when the gate was closed. The rule missed the recoveries of 2009, 2016 and 2020.

A 200-day mean falls slowly. So the old gate stayed closed for weeks after oil had stopped falling. It measured how far oil had fallen, and not whether bad news still came.

This revision makes one change. In a slump, the rule leaves HYG only when oil also fell over the last 21 trading days. The window of 200 days and the floor of 0.8 stay as they were.

The change does not make the first exit earlier. The old rule also took losses before its gate closed, and this one takes the same losses.

## The mechanism

A high-yield bond is a safe bond less a put on the issuer's assets (Merton 1974). Oil and gas companies are a large group of high-yield issuers, and the oil price sets the value of their assets. Far below its recent level, oil brings many of them near default, so each further fall costs their bonds more than the same fall in normal times.

Cohen and Frazzini (2008) report that last month's news about a firm's customers predicts the firm's own share return in the next month. If bonds are slow in the same way, the loss that is still to come follows a month in which oil fell. After a month in which oil rose, the late news is good, and there is no reason to be out. The step from linked shares to oil and bonds is this thesis's own claim, not theirs.

The side that loses is the holder of high-yield credit that reacts late to a fall in oil.

## The sources

- Cohen, L. and Frazzini, A. (2008). Economic Links and Predictable Returns. *Journal of Finance* 63(4), August 2008. `docs/literature/economic-links-predictable-returns.md` reviews its abstract and public summaries. The review could not check the end of the sample, so this thesis gives none.
- Merton (1974), for the bond as a safe bond less a put. Issue #3898 covers it.
- Driesprong, Jacobsen and Maat (2008) point the other way for shares: a fall in oil comes before higher stock returns. `docs/literature/striking-oil-equity-predictability.md` reviews them. Their result is about all months, and this rule acts only in a slump. But high-yield bonds move with shares, so this is a reason to doubt the claim.

This run is unattended, so no new source was read.

**Hindsight.** The change was chosen after reading the old unit's results to 22 December 2026, which show that its closed gate missed recoveries. A rule that is out for fewer of those days is likely to look better than the old one on the same history. So a gain over the old rule is weak evidence. The test that counts is against HYG. HYG's return on the days when this new gate is closed was not computed before the test.

## What the dependency graph says

`docs/tickers/` has no report on HYG. This thesis uses no edge from the graph, and the spec names none.

## The exact rule

- **Universe:** `HYG`. The rule reads `CL` (the front WTI crude oil future, Yahoo's `CL=F`) and never holds it.
- **Gate:** hold `HYG` when `CL` is at or above 0.8 times the mean of its last 200 daily closes, or when `CL`'s return over the last 21 daily bars is above 0. Else hold three-month Treasury bills.
- **Horizon:** daily.
- **Parameters:** `window: 200` and `floor: 0.8` come from the old unit. `recent: 21` is one month of trading days, the lag in Cohen and Frazzini. No other value was tried.
- **Sizing:** the whole book in `HYG` while the gate is open.
- **Benchmark:** `HYG` bought and held.
- **Family:** `hyg-crude-oil-slump-exit`. This is the family's second trial.

## The result expected, and what refutes it

Expected: the rule is out of HYG for 5% to 8% of the days, against 11% for the old rule. It does better than the old rule. Its largest loss is a little below HYG's. A Sharpe ratio much above HYG's is not expected, because the rule acts on few days.

Refuted if any of these is true:

- The net Sharpe ratio is not above HYG's.
- The deflated Sharpe ratio is below the harness's level.
- HYG earns more than bills, on average, on the days when the gate is closed. That would refute the mechanism, whatever the verdict.

## The test

`uv run python scripts/backtest.py hyg-crude-oil-slump-exit --family`, from 28 January 2008 to 23 December 2026 (4,758 daily periods). It reran the old unit too, so both records count the family's two trials. The old unit's verdict is still rejected.

## The result

**Verdict label: rejected.** The deflated Sharpe ratio is 0.894 against the level 0.95, over 2 trials. StepM does not reject a zero alpha. The check of the excess after costs and UK tax also fails: the monthly Sharpe ratio is 0.012 below HYG's (one-sided p = 0.62).

The figures in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | This rule | The old rule | HYG bought and held |
| --- | --- | --- | --- |
| Total | +113.0% | +63.5% | +108.4% |
| A year | +4.1% | +2.6% | +4.0% |
| Volatility | 9.0% | 8.5% | 10.8% |
| Sharpe ratio | +0.34 | +0.19 | +0.28 |
| Max drawdown | −30.3% | −30.3% | −34.7% |
| Days in HYG | 92% | 89% | 100% |
| Switches | 76 | 52 | 0 |
| Costs, of capital | 18.5% | 8.4% | |

**The thesis is not shown.** Of the three results that would refute it, one came true:

- The net Sharpe ratio is above HYG's before UK tax: +0.34 against +0.28. After UK tax it is not.
- The deflated Sharpe ratio is below the level. This refutes the thesis by its own terms.
- HYG earned less than bills on the days when the gate was closed. The sign is right, but the t is only −0.52, so chance explains it.

HYG's return over bills, by the state of the gate:

| Gate | Days | Mean a day | t |
| --- | --- | --- | --- |
| Open (held here) | 4,384 | +0.016% | +1.79 |
| Closed (left out here) | 374 | −0.036% | −0.52 |

The exposure-matched null puts the rule's choice of days at the 54th percentile (p = 0.46). So about half of the random choices of the same number of days did better.

**The change did what it was made to do.** On the 169 days that the old rule was out and this one was in, HYG beat bills by 0.21% a day (t = +2.67). This is the recovery that the old rule missed. But the change was chosen because the old unit's results showed those recoveries, so this t is not a fair test.

**One year makes the difference.** In 2009 the rule made 43.8%, against HYG's 26.5%. In the other years of oil slumps the gap was small or went the other way:

| Year | This rule | HYG |
| --- | --- | --- |
| 2008 | −19.1% | −17.1% |
| 2009 | +43.8% | +26.5% |
| 2014 | +2.5% | +1.1% |
| 2015 | −5.9% | −5.8% |
| 2016 | +10.3% | +12.5% |
| 2020 | +5.7% | +3.7% |

In February 2009 the gate was closed for 17 days, and HYG fell 7.9% in them. The other long spells also show small losses in HYG: 1.7% from October 2008 to January 2009, 5.3% from December 2015 to February 2016, and 2.5% from March to May 2020.

**The first exit is still late.** The largest loss is the same as the old rule's, to the day. It ran from 1 May to 10 October 2008, and the gate first closed on 14 October. The thesis expected this.

**The cost of the change is more trading.** The 21-day return crosses zero often in a slump, so the rule switched 76 times against 52, and costs more than doubled.

**After the source,** from 2009, the rule's Sharpe ratio is +0.74 against HYG's +0.61, with a mean excess of +0.0005% a period. That span includes 2009, and the rule was fitted to it in part, so it is not out of sample for this revision.

## What the unit had to do without

- **An energy high-yield index.** HYG holds all sectors, so losses in energy bonds are diluted.
- **More slumps.** HYG started in April 2007, so the test has about four long oil slumps. The gain rests mostly on one of them.
- **Fresh data.** The change was made from the results of the same history. Only days after 23 December 2026 can test it fairly.

## Wanted

`ice-bofa-us-high-yield-energy` (ICE Data Indices, paid) is recorded under `wanted` in the spec, as for the old unit.

## Literature issues opened

None. Issue #3898 covers Merton (1974). `docs/literature/` already covers Cohen and Frazzini (2008) and Driesprong, Jacobsen and Maat (2008).
