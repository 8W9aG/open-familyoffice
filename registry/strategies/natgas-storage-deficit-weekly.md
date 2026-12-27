# Hold natural gas futures in the weeks when US gas storage is in deficit

Draw `draw-1225163600`: an explore draw for a weekly strategy in the futures market. It tests the first idea in the research report on `NG` (`docs/tickers/NG.md`, `data_through: 2026-12-22`). This thesis was written before any test.

## In brief

- **Claim:** Natural gas futures earn more in the weeks when US gas storage is below its five-year mean for the week than in the other weeks.
- **Rule:** Each week, hold NG long while storage is below the mean of the same week in the five years before, else three-month bills.
- **Result:** Return -10.1% a year against bills' +1.6% from 2007 to 2026, Sharpe -0.24, with a drawdown of 92%; rejected.

## The claim

Henry Hub natural gas futures (`NG`) earn more in the weeks when US working gas in storage is below its mean for the same week of the five years before than in the other weeks. A rule that holds `NG` only in the deficit weeks, and bills otherwise, earns more than bills after costs.

## The mechanism

The theory of storage says that a low stock leaves little to absorb a shock, such as a cold spell. Holders of the physical gas then value it more, the futures curve slopes down, and hedgers pay speculators more to carry the price risk. When the stock is high, the curve slopes up, and a holder of the front contract pays to roll it. The report on `NG` shows how large that payment is: the back-adjusted series lost 99.7% from 2000 to 2026, while the raw price fell by 26%. So a rule that stays out while gas is plentiful could avoid the weeks when the roll costs most.

The comparison with the same week of past years takes out the season, which the curve already prices.

Who loses: hedgers who pay for insurance when stocks are thin. In the surplus weeks, the losers are the holders that the rule leaves behind, such as index funds that hold gas at all times.

## The sources

- **Main source:** the first idea in section 8 of `docs/tickers/NG.md`, with `data_through: 2026-12-22`. The report read the whole history up to that day, so the idea carries hindsight. The spec splits the backtest at that date (`source.sample_end`), which leaves almost no span after it.
- **The theory:** Gorton, Hayashi and Rouwenhorst (2013), reviewed in `docs/literature/commodity-futures-fundamentals.md`. They find that low inventories predict higher futures returns across 31 commodities. The review was made from the abstract, and it gives no coefficient for natural gas. `natgas-storage-deficit-hourly` gives the paper's sample end as January 2011. The whole of this test falls after that.
- **The same idea on other units:** `natgas-storage-deficit-hourly` was long in deficit and short in surplus, on about two years of hourly bars, and was rejected with 10 changes of side. `crude-stocks-low-cl-weekly` and `distillate-stocks-low-ho-cl-weekly` used the same mean on oil and were rejected. So the prior is weak.

This unit revises `natgas-storage-deficit-hourly`, so it names it as its `family`. It changes two things that the write-up there gave as faults: the bars are daily and back-adjusted at each roll, and the sample is about 12 years in place of two. It also drops the short side. The largest jumps in `NG` are upward, so a short position carries a risk that the theory doesn't pay for.

## What the dependency graph says

Section 4 of `docs/tickers/NG.md` says that the latest build has no usable edge for `NG`. The storage series isn't a member of the graph. So the thesis uses no edge, and it neither agrees nor disagrees with the graph.

## The exact rule

- **Ticker:** `NG`, Yahoo's continuous front month, back-adjusted by ratio at each roll.
- **Signal:** `stocks` in `macro-calendar`'s `ngs.storage`, Lower 48 working gas in Bcf, from the last weekly report visible when the rule acts. Its mean is that of the stocks 52, 104, 156, 208 and 260 reports before.
- **Position:** each week, hold `NG` long at full weight while the mean less the stocks is above 0. Hold three-month bills otherwise.
- **Parameters:** the five lags, the count of 5 years and the line at 0. All come from `natgas-storage-deficit-hourly`, and none is fitted or searched.
- **Start:** the stored reports start on 7 January 2010, so the mean needs 261 reports, to about January 2015.
- **Benchmark:** cash. `NG` held all the time lost most of its value, so any rule that is often in bills beats it. Bills are the harder and more honest test.

## The result expected, and what refutes it

I expect a small effect at most. The five-year deficit is printed in each EIA report, so the market knows it, and the two tests on oil found nothing. At a volatility of more than 50% a year, compounding alone costs a full position over 10% a year.

The thesis is refuted if any of these holds:

- `NG`'s mean return in the deficit weeks is not above its mean in the surplus weeks.
- The rule's net Sharpe ratio over bills is not above 0.
- The rule fails the deflated Sharpe ratio, counted over its family.

## The result

`uv run python scripts/backtest.py natgas-storage-deficit-weekly --family` ran from 2015-01-06 to 2026-12-23, 3,011 daily periods (`backtests/natgas-storage-deficit-weekly.json`). The verdict is **rejected**. The figures are net of costs and before UK tax.

| | The rule | Bills (DTB3) |
| --- | ---: | ---: |
| Return a year | −5.4% | +2.2% |
| Volatility | 35.5% | 0.2% |
| Sharpe ratio | −0.04 | — |
| Largest drawdown | −72.7% | 0.0% |
| Costs, in total | 88.2% of capital | — |

- **Checks failed:** the deflated Sharpe ratio (0.093 against 0.95, over two trials in the family), StepM on alpha, the excess over bills after costs and tax, and the drawdown cap of 50%. The look-ahead oracle and the position check passed.
- **Time in the market:** 38.8% of the days, in 19 spells.
- **After the source:** only one period falls after `data_through`, 2026-12-22. So the check can't judge the idea out of sample.
- **The family:** the rerun of `natgas-storage-deficit-hourly` now counts two trials. It is still rejected.

**The held weeks against the other weeks.** I worked this out outside the harness, from the same stored bars and reports, before costs. Each week runs from the close of its first session to the close of the next week's first session.

| Weeks | Count | Mean return of `NG` | Standard error |
| --- | ---: | ---: | ---: |
| Deficit | 242 | +0.35% | 0.51% |
| Surplus | 382 | −0.17% | 0.45% |

The gap is +0.52% a week, with a standard error of 0.68%. So the sign agrees with the theory, but the gap is less than one standard error. The harness's own test agrees: a random choice of days at the same exposure does as well 31% of the time.

**Why the rule still lost.** Two things took more than the held weeks gave:

- **Volatility.** The mean of the held weeks is +0.35% as a simple return, and only +0.03% as a log return. Compounding at this volatility took nearly all of it.
- **Costs.** They came to 88% of capital over 12 years, for the trades and for each monthly roll. The harness estimates the spread from the daily ranges, and other write-ups on `NG` say that this is probably far too high. But the verdict doesn't rest on it. With no cost at all, I estimate a Sharpe ratio over bills of about +0.17. Over 12 years, that is about 0.6 standard errors above zero, so it would fail the deflated Sharpe ratio too.

**The thesis is refuted,** by two of the three tests set before the run. The net Sharpe ratio isn't above 0, and the rule fails the deflated Sharpe ratio. The first test didn't refute it, because the deficit weeks had the higher mean. That is no evidence for it either, at less than one standard error. Three long spells made all of the held gain in log terms: 97 weeks from December 2017, 42 from March 2021 and 41 from February 2022. So the sample is closer to three events than to 242 weeks.

This agrees with `crude-stocks-low-cl-weekly` and `distillate-stocks-low-ho-cl-weekly`. A deficit printed in a public report has not paid a holder of energy futures in this project's tests.

## What it did without

- **Single contracts and the curve.** The theory works through the slope of the curve, and Yahoo's series gives only the front month. The series also holds each contract to its last day, so the held weeks book jumps that a trader who rolled earlier would not get.
- **A quoted spread.** The costs rest on an estimate from daily ranges.
- **Storage as first published.** In the first runs, `ngs.storage` held EIA's latest values (#1502 changed that), so a past gate can read a number revised later. The revisions are small against most deficits, but they can move the days near the line at 0.
- **More history.** The reports start in 2010, so the five-year mean starts in 2015.

The datasets that would help are under `wanted` in the spec.

## Literature issues opened

None. `docs/literature/commodity-futures-fundamentals.md` already reviews the one paper that the thesis cites.

## Rerun with the reports from before January 2010 (2026-12-27, #1501)

The series of EIA's gas storage report in `macro-calendar` now start in May 2002, not in January 2010. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2015-01-06 to 2026-12-23 | 2007-05-08 to 2026-12-23 |
| Return a year, net | -5.36% | -10.30% |
| Sharpe ratio, net | -0.039 | -0.251 |
| Maximum drawdown | -72.7% | -92.2% |
| Benchmark's return a year | +2.19% | +1.57% |
| Time in market | 38.8% | 35.7% |
| Deflated Sharpe ratio | 0.093 | 0.021 |

The verdict does not change.

## Rerun with the values as first published (2026-12-27, #1502)

`ngs.storage` now holds each week as its report printed it, and each revision from the report that it came out with. The earlier runs read EIA's latest values from the start. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -10.30% | -10.10% |
| Sharpe ratio, net | -0.251 | -0.245 |
| Maximum drawdown | -92.2% | -91.8% |
| Deflated Sharpe ratio | 0.021 | 0.022 |

The verdict does not change.

## Rerun with two release times corrected (2026-12-27, #4478)

Two times in `ngs.storage` were too early. The report of February 2010 came out on Friday the 12th, after a snowstorm. EIA first gave the totals of five regions on 16 November 2015, not on the 13th. No figure in the record changes, so neither error had moved a weekly decision. The verdict stays rejected.
