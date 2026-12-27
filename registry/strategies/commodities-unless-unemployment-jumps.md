# Commodity ETFs unless unemployment jumps and is still rising

Draw `draw-1213222635`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-while-unemployment-falls`, as trial 2 of its family. This thesis was committed before any test.

## In brief

- **Claim:** Commodity ETFs lose to bills only while US unemployment has jumped and is still rising, not whenever it drifts up.
- **Rule:** Each quarter, hold DBA, DBB, DBE, USO and SLV equally unless the three-month mean unemployment rate is 0.5 points over its 12-month low and still rising, else bills.
- **Result:** Sharpe +0.21 against the five funds' +0.12 from 2006 to 2026, with a drawdown of 72% against 74%; rejected.

## The claim

Commodity ETFs earn less than bills only in the part of a recession when US unemployment has jumped and is still rising, not whenever unemployment drifts up. At the start of each quarter, hold `DBA`, `DBB`, `DBE`, `USO` and `SLV` in equal shares unless both of these are true of the three-month mean of the US unemployment rate (`fred/UNRATE`, as known then):

1. It is at least 0.5 points above its lowest value over the twelve months before (a Sahm-style jump).
2. It is above its value three months earlier (it is still rising).

Hold bills in a quarter when both are true. This should give a higher Sharpe ratio than the parent and than the five funds held long in equal shares, with a smaller maximum drawdown than the five funds.

## What failed in the parent, and what this changes

The parent, `commodities-while-unemployment-falls`, held the funds while the three-month mean of `UNRATE` was at or below its value a year earlier. Its verdict was **rejected**: Sharpe -0.17 against the five funds' +0.12 from 2006 to 2026. Its write-up names three failures:

- **A false exit.** From October 2023 it held bills while unemployment drifted up by about half a point with no recession, through the funds' best three years (+101.6% for the five funds). Any rise over a year was an exit. Here only a jump of 0.5 points over the recent low is an exit, and only while the mean still rises.
- **A late return.** It missed the recovery from mid-2020 (+55.2%), because unemployment was still above its level of a year earlier. Here the second condition ends the exit once the three-month mean falls, which it did from the third quarter of 2020.
- **The 2011 to 2020 bear market.** It held the funds through it while unemployment fell. This revision does not change that. The parent's write-up reads that fall as one of supply and of slower growth in China, which no US labour signal can see. Siblings that added a trend filter to a macro signal (`commodities-breakeven-trend-confirmed`, `commodities-in-inflation-trend`) cut the drawdown but lost Sharpe, so this trial does not add one. It isolates one question: is the labour signal useful when it is read only as a recession signal?

The parent's one good exit, in 2008, should stay: the three-month mean rose more than 0.5 points over its low in the first half of 2008, and rose until late 2009.

## The mechanism

- Energy, industrial metals, silver and, less so, grains are inputs to production. In a recession, output and orders fall, stocks of the physical goods build up, spot prices fall, and futures curves go into contango, so a fund that rolls futures also loses on each roll (`docs/literature/commodity-futures-facts.md`, point 2; `docs/literature/carry.md`).
- A jump of half a point in the three-month mean over its recent low has come only near the start of a US recession. A slower drift does not mark a fall in demand. So the exit should come less often, and mostly when demand falls.
- Prices of commodities turn up before unemployment turns down, but unemployment stops rising at about the trough. So the exit should end at about the time the funds recover, not a year after.
- Who loses: holders who keep a commodity allocation through a recession and pay the roll in contango, such as index funds and long-only inflation hedges.

## The sources

- Gorton, G. and Rouwenhorst, K. G. (2006). *Facts and Fantasies about Commodity Futures*. NBER working paper, revised March 2006 (`docs/literature/commodity-futures-facts.md`). Its sample ends in **2004**, and it was published in **2006**, as the parent records. The backtest splits there. Every ETF here starts after that date, so the whole sample is after the source.
- The threshold of 0.5 points over the twelve-month low is the form of the Sahm rule. No page in `docs/literature/` reviews it, and this run reads no outside pages, so this thesis cites no paper for it and gives it no sample end or publication date. The threshold and the windows are fixed here before any test, and they are not tuned.
- The parent and this revision share a family, `commodities-while-unemployment-falls`, so the deflated Sharpe ratio counts two trials.

## What the dependency graph says

None of `DBA`, `DBB`, `DBE`, `USO` or `SLV` has a ticker report in `docs/tickers/`. In the build as of 2020-01-01 (`registry/graphs/suggested-edges.json`), `fred/UNRATE` has one usable edge, onto `ENZL`, and none onto these funds, as the parent records. This thesis uses no edge from the graph.

## The exact rule

- Tickers: `DBA`, `DBB`, `DBE`, `USO`, `SLV`, from Yahoo Finance.
- Dataset: `fred` / `UNRATE`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters: `smooth: 3` (three monthly values), `year: 12` (twelve monthly values), `quarter: 3` (three monthly values), `jump: 0.5` (points), `zero: 0`.
- Let `m = mean(series(fred.UNRATE), smooth)`.
- Condition to hold: `difference(m, min(lag(m, 1), year)) < $jump or difference(m, lag(m, quarter)) <= $zero`.
- Sizing: `weights: equal`, `side: long`, a fifth each when the condition holds, else bills.
- Benchmark: the default, the five funds held long in equal shares.

## The result expected, and what refutes it

Expected: the rule holds bills in about 2008 to 2009 and in the second quarter of 2020, and perhaps for a quarter in late 2024, and holds the funds in all other quarters, about 85% to 90% of the time. Its returns should then be close to the five funds', with a higher Sharpe ratio and a smaller drawdown, because it avoids the second half of 2008. The 2011 to 2020 fall stays in both, so the drawdown may be only some points smaller. With about 80 quarters and two recessions, the deflated Sharpe ratio over two trials will likely fail; the verdict is then likely rejected even if the thesis holds against the benchmark.

Refuted if the net Sharpe ratio is not above the five funds', or if the maximum drawdown is not smaller than theirs.

## The result

The harness ran the spec from July 2006 to December 2026 (`backtests/commodities-unless-unemployment-jumps.json`), with costs taken off, before UK tax. The benchmark is the five funds in equal shares, reset each quarter. The verdict is **rejected**.

| | The rule | The parent | The five funds, reset quarterly |
| --- | --- | --- | --- |
| Return a year, net | +3.9% | -2.0% | +2.2% |
| Volatility | 17.7% | 15.0% | 20.3% |
| Sharpe ratio | +0.21 | -0.17 | +0.12 |
| Maximum drawdown | -71.6% | -71.6% | -73.7% |

- It held the funds 89% of the time. Its deflated Sharpe ratio is 0.62 over the family's two trials, against the level of 0.95. StepM does not reject a zero alpha. Its mean excess over the benchmark after costs and tax is slightly negative (-0.0013% a period), so the higher Sharpe ratio comes from lower volatility, not from a higher mean return a period.
- In the market, its returns match the benchmark's, as they must. The whole difference comes from the three spans in bills.

| Span | State | The rule | The five funds |
| --- | --- | --- | --- |
| Jul 2006 to Jul 2008 | held | +53.0% | +50.1% |
| Jul 2008 to Apr 2010 | bills | +1.4% | -33.2% |
| Apr 2010 to Jul 2020 | held | -51.7% | -51.5% |
| Jul 2020 to Oct 2020 | bills | -1.6% | +6.8% |
| Oct 2020 to Oct 2024 | held | +95.1% | +97.4% |
| Oct 2024 to Jan 2025 | bills | +0.9% | +0.2% |
| Jan 2025 to Dec 2026 | held | +50.6% | +50.6% |

**The thesis holds by its own test, but only narrowly, and the verdict is rejected.** The Sharpe ratio is above the five funds' (+0.21 against +0.12), and the drawdown is smaller, by two points only. Both fixes did what the thesis said:

- **The false exit is gone.** The parent held bills from October 2023 to October 2026 and missed +101.6%. This rule held the funds through that span, except for one quarter at the end of 2024, when the three-month mean was briefly 0.5 points over its low and still rising. The funds gained 0.2% in that quarter, so the exit cost nothing.
- **The return in 2020 came a year sooner.** The rule was in bills for one quarter, from July to October 2020, because at the start of July the latest known value (May) still left the three-month mean rising. The parent was out until July 2021.
- **The 2008 exit came later and was better.** The jump came in mid-2008, not at the start of the year. The rule held through the first half of 2008, when the funds still rose, and left before the fall. It saved about 33 points by April 2010.

What it did not fix is what the thesis said it would not fix: the funds lost half their value from 2010 to 2020 while unemployment fell, and the rule held them all the way. That fall sets the maximum drawdown for the rule, the parent and the benchmark alike, which is why the three drawdowns are almost the same. A labour signal reads only US demand, and that bear market was not one of US demand.

With two recessions in 80 quarters, the result rests on two decisions, 2008 and 2020. The 2008 exit makes all of the gain. A single good exit cannot pass the deflated Sharpe ratio, and it did not.

**After the source.** Every period is after Gorton and Rouwenhorst's sample end of 2004. After it the harness gives a Sharpe ratio of +0.30 against the benchmark's +0.21 on its own basis, so the edge over the benchmark holds after the source.

## What it had to do without

- **A short sample.** The DB funds start in 2007, so the sample has about 80 quarters and two recessions. The rule's whole gain comes from one of them.
- **A citation for the threshold.** The jump of 0.5 points is the Sahm rule's form. No page in `docs/literature/` reviews it, and this unattended run reads no outside pages, so the spec cites only Gorton and Rouwenhorst (2006).
- **A US measure for a world market,** as in the parent. A global measure of activity would fit the mechanism better.
- **Five ETFs,** of which `DBE` and `USO` overlap.

## Datasets that would help

Recorded under `wanted` in the YAML: continuous commodity futures with stated rolls from the 1980s, so the rule sees the recessions of 1990, 2001 and 2008, not only 2008 and 2020.

## Literature

The thesis cites Gorton and Rouwenhorst (2006), which `docs/literature/commodity-futures-facts.md` covers. The Sahm rule (Sahm, 2019, *Direct Stimulus Payments to Individuals*, The Hamilton Project) has no page in `docs/literature/`; #2972 asks for its review.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.90% | +3.93% |
| Sharpe ratio, net | +0.206 | +0.208 |
| Maximum drawdown | -71.6% | -71.6% |
| Costs, of capital | 6.6% | 5.5% |
| Deflated Sharpe ratio | 0.569 | 0.572 |

The verdict does not change.
