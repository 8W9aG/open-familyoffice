# Commodity ETFs unless unemployment jumps and is still rising

Draw `draw-1213222635`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-while-unemployment-falls`, as trial 2 of its family. This thesis was committed before any test.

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
