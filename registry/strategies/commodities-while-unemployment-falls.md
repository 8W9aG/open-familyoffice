# Commodity ETFs while unemployment is not rising

Draw `draw-1213021814`: an explore draw for a quarterly strategy in the commodities market. This thesis was committed before any test.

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
