# Commodity ETFs while unemployment is not rising

Draw `draw-1213021814`: an explore draw for a quarterly strategy in the commodities market. This thesis was committed before any test.

## In brief

- **Claim:** Commodity ETFs earn more than bills while US unemployment is steady or falling.
- **Rule:** Each quarter, hold DBA, DBB, DBE, USO and SLV equally while the three-month mean unemployment rate is at or below its value a year earlier, else bills.
- **Result:** Sharpe -0.17 against the five funds' +0.12 from 2006 to 2026, with a drawdown of 72% against 74%; rejected.

## The claim

Commodity ETFs earn more than bills while the US labour market is steady or getting stronger, and less than bills while it gets weaker. At the start of each quarter, hold `DBA`, `DBB`, `DBE`, `USO` and `SLV` in equal shares while the three-month mean of the US unemployment rate (`fred/UNRATE`, as known then) is at or below its value twelve months earlier. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller maximum drawdown than the five funds held long in equal shares.

## The mechanism

- Energy, industrial metals, silver and, less so, grains are inputs to production. Demand for them follows activity. When unemployment rises, output and orders fall, stocks of the physical goods build up, and spot prices fall. Futures curves then go into contango, so a fund that rolls futures also loses on each roll (`docs/literature/commodity-futures-facts.md`, point 2; `docs/literature/carry.md`).
- Unemployment moves slowly and in long runs. A one-year rise usually continues for some quarters. The rule reads only data that is published, so it is late at each turn. It can still avoid the long part of a fall in demand, such as the second half of 2008 and 2009, or 2015 if unemployment had risen then (it did not).
- Who loses: holders who keep a commodity allocation whatever the cycle, such as index funds and long-only inflation hedges, and who pay the roll in contango through a recession.
- The rule has a known weak point. Commodity prices can fall before unemployment rises (mid-2008, 2014–2015, March 2020) and can recover before unemployment falls (2009, mid-2020). The rule holds the funds through the first and misses the start of the second.

## The sources

- Gorton, G. and Rouwenhorst, K. G. (2006). *Facts and Fantasies about Commodity Futures*. NBER working paper, revised March 2006 (`docs/literature/commodity-futures-facts.md`). Its sample ends in **2004**, and it was published in **2006**, as `commodities-in-inflation` records. The backtest splits there. Every ETF here starts after that date, so the whole sample is after the source. The paper shows that its commodity index moved with inflation and against stocks and bonds at long horizons. Its Section 7, on the business cycle, is not reviewed in `docs/literature/`, so this thesis does not rest on that section's numbers. The link from the labour market to commodity demand is this thesis's own.
- `tlt-unemployment-trend` uses the same signal, the one-year change in the three-month mean of `UNRATE`, the other way round, on long Treasuries. It is a separate unit with a different asset and a different sign, not a revision.
- `commodities-in-inflation` and `commodity-etfs-dollar-falling-quarter` time the same kind of basket on inflation and on the dollar. No unit times commodity ETFs on the labour market.

## What the dependency graph says

None of `DBA`, `DBB`, `DBE`, `USO` or `SLV` has a ticker report in `docs/tickers/`. In the build as of 2020-01-01 (`registry/graphs/suggested-edges.json`), `fred/UNRATE` has one usable edge, onto `ENZL`, and none onto these funds. The draw suggests edges from euro-area inflation onto `DBE` and `USO`, from a Danish rate onto `DBB`, and from `EZA` and `EEM` at a daily lag; `uso-euro-inflation-easing` and `dbb-danish-rate-easing` already test two of them. So this thesis uses no edge from the graph.

## The exact rule

- Tickers: `DBA`, `DBB`, `DBE`, `USO`, `SLV`, from Yahoo Finance. None pays a regular dividend.
- Dataset: `fred` / `UNRATE`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters: `smooth: 3` (three monthly values), `year: 12` (twelve monthly values), `zero: 0`.
- Condition: `difference(mean(series(fred.UNRATE), smooth), lag(mean(series(fred.UNRATE), smooth), year)) <= $zero`.
- Sizing: `weights: equal`, `side: long`, a fifth each when the condition holds, else bills.
- Benchmark: the default, the five funds held long in equal shares.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than the equal-weighted five funds, and a smaller maximum drawdown, because the rule holds bills from about late 2008 through 2010 and from mid-2020 into 2021. The DB funds start in 2007, so the sample has about 75 quarters and only three rises in unemployment (2008, 2020, 2024). The deflated Sharpe ratio may fail only because the sample is short.

Refuted if the net Sharpe ratio is not above the benchmark's, or if the maximum drawdown is not smaller.

## The result

The harness ran the spec from July 2006 to December 2026 (`backtests/commodities-while-unemployment-falls.json`), with costs taken off, before UK tax. The benchmark is the five funds in equal shares, reset each quarter. The verdict is **rejected**.

| | The rule | The five funds, reset quarterly |
| --- | --- | --- |
| Return a year, net | -2.0% | +2.2% |
| Volatility | 15.0% | 20.3% |
| Sharpe ratio | -0.17 | +0.12 |
| Maximum drawdown | -71.6% | -73.7% |

- It held the funds 67% of the time. Its deflated Sharpe ratio is 0.22 over one trial, and StepM does not reject a zero alpha. Its mean excess over the benchmark after costs and tax is negative.
- In the market, its returns match the benchmark's almost exactly, as they must: it holds the same funds. So the whole result comes from which quarters it held bills.

| Span | State | The rule | The five funds |
| --- | --- | --- | --- |
| Jul 2006 to Jan 2008 | held | +17.7% | +15.5% |
| Jan 2008 to Oct 2010 | bills | +1.3% | -12.5% |
| Oct 2010 to Jul 2020 | held | -52.0% | -51.6% |
| Jul 2020 to Jul 2021 | bills | +0.1% | +55.2% |
| Jul 2021 to Oct 2023 | held | +19.5% | +19.8% |
| Oct 2023 to Oct 2026 | bills | +14.0% | +101.6% |
| Oct 2026 to Dec 2026 | held | -15.4% | -15.2% |

**The thesis is refuted.** The Sharpe ratio is below the benchmark's, and the drawdown is only two points smaller. The rule did what was expected in the financial crisis: it went to bills at the start of 2008 and saved about 14 points by October 2010. But that was its only good exit. It held the funds through the commodity bear market of 2011 to 2020, when unemployment fell all the way and the funds lost half their value. That fall did not come from weak US demand; a likely reading is supply, such as US shale oil, and slower growth in China. It missed the recovery from mid-2020, because unemployment was still above its level of a year earlier. And from October 2023 it held bills while unemployment drifted up by about half a point, through the funds' best three years in the sample, which silver led. A slow rise in unemployment with no recession is a false signal for commodities.

**After the source.** Every period is after Gorton and Rouwenhorst's sample end of 2004. After it the harness gives a Sharpe ratio of -0.06 against the benchmark's +0.21 on its own basis, so the gap holds.

## What it had to do without

- **A short sample.** The DB funds start in 2007, so the sample has about 80 quarters and three rises in unemployment. One of those (2023 to 2026) had no recession.
- **A US measure for a world market.** Commodity demand is global; China's growth drove metals and energy in 2002 to 2011 and 2015 to 2016. A global measure of activity would fit the mechanism better than US unemployment.
- **Five ETFs.** `DBE` and `USO` overlap, so energy is about two fifths of the basket.

## Datasets that would help

Recorded under `wanted` in the YAML: continuous commodity futures with stated rolls from the 1980s, so the rule sees the rises in unemployment of 1990, 2001 and 2008, not one recession.

## Literature

The thesis cites only Gorton and Rouwenhorst (2006), which `docs/literature/commodity-futures-facts.md` covers. No new literature issue.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.03% | -2.01% |
| Sharpe ratio, net | -0.173 | -0.172 |
| Maximum drawdown | -71.6% | -71.6% |
| Costs, of capital | 3.9% | 3.7% |
| Deflated Sharpe ratio | 0.061 | 0.062 |

The verdict does not change.
