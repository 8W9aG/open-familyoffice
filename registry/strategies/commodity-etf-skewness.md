## In brief

- **Claim:** Commodity funds whose daily returns were negatively skewed over the past year beat those with positive skew over the next month.
- **Rule:** Each month, hold the two of DBA, DBB, DBE, USO, SLV and GLD with the most negative 252-day skewness long and the two with the most positive short.
- **Result:** Sharpe −0.21 against the six funds' +0.20 from 2007 to 2026, with a drawdown of 50% against 65%; rejected.

## Thesis

**The claim.** Among six US-listed commodity funds (DBA, DBB, DBE, USO, SLV, GLD), the two whose daily returns had the most negative skewness over the past year earn more over the next month than the two with the most positive skewness. A book long the two negative-skew funds and short the two positive-skew ones earns a positive excess return.

**The mechanism.** Fernandez-Perez, Frijns, Fuertes and Miffre (2018) find that commodity futures with negatively skewed past returns earn more than those with positively skewed past returns. They give two causes. Investors with the preferences of cumulative prospect theory overweight small chances of a large gain, so they overpay for lottery-like, positive-skew contracts and underpay for negative-skew ones. And hedgers hedge selectively: producers hedge more when they fear a crash in prices, which puts pressure on the futures price of negative-skew contracts. The losers are the speculators who buy positive-skew commodities for their upside, and the hedgers who pay a premium to sell the negative-skew ones. The paper finds that the negative-skew quintile tends to be more backwardated than the positive-skew quintile, so part of the edge overlaps the term-structure premium.

**The sources.** Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. and Miffre, J. (2018), "The skewness of commodity futures returns", *Journal of Banking & Finance* 86, 143–158, doi:10.1016/j.jbankfin.2017.06.015. I read the accepted manuscript (accepted 30 June 2017). It states: "The sample period is January 1987 to November 2014", for 27 commodity futures. So the sample end is 2014-11-30, and the publication is 2018 (volume 86, January 2018). Its rule, from the manuscript: at each month-end, "the Pearson's moment coefficient of skewness of each commodity ... using the daily return history in the preceding 12-month window"; sort into quintiles; take "fully-collateralized long positions in the 20% of commodities with the most negative skew" and short the 20% with the most positive skew, held for one month. It reports "a mean excess return of 8.01% a year (Newey-West t-statistic of 3.83), a Sharpe ratio of 0.7848". That backtest is not evidence here: only the harness's result is.

**The exact rule.** At the start of each month, score each fund on the negative of the skewness of its daily returns over the last `window` = 252 trading days (the sample skewness, the third central moment over the cube of the standard deviation). Hold the `holdings` = 2 highest scores (the most negative skew) long and the 2 lowest (the most positive skew) short, in equal shares, half the gross on each side. The benchmark is 1/N of the six funds held long.

**What it does without.** Six funds, not 27 futures, so each leg holds two funds, a third of the universe and not a fifth. DBE and USO both hold crude oil, so the cross-section is smaller than six. The funds start in 2006 and 2007, so the paper's own years before 2007 are not tested. The grammar has no skewness operator, so one is added in its own PR first, with tests.

**The result expected.** A positive mean excess return over the benchmark, a Sharpe ratio of the long-short book above 0, and a positive mean excess after the source's sample end (December 2014 on).

**What refutes it.** A long-short Sharpe ratio at or below 0 over the full sample, or a mean excess at or below 0 after 2014-11-30.

## The test

`uv run python scripts/backtest.py commodity-etf-skewness`, one trial, on Yahoo's daily bars from 2007-05-02 to 2026-12-03 (4,930 periods), rebalanced at the start of each month. The `skewness` operator came first, in its own PR (#2029).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.188 against the level 0.95, over 1 trial. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs is −0.000269 a period.

| Metric | The strategy, net | Buy and hold of the six | 1/N of the six |
| --- | --- | --- | --- |
| A year | −2.4% | +3.7% | +2.1% |
| Volatility | 14.5% | 18.8% | — |
| Sharpe ratio | −0.20 | +0.21 | +0.21 |
| Max drawdown | −49.2% | −58.0% | −71.4% |
| Mean gross exposure | 100.3% | 100% | 100% |

Before costs the Sharpe ratio is about 0: the costs take 10,881% of it, so the signal earned close to nothing and the monthly turnover turned that into a loss. The alphas on the Fama–French five factors with momentum (−2.3% a year, standard error 3.2%) and on Carhart's four (−2.4%, 3.2%) are not distinguishable from 0, with an R² under 0.3%.

**The `after the source` check.** Split at the source's sample end, 2014-11-30:

| Span | Periods | Sharpe ratio | The benchmark's | Mean excess a period |
| --- | --- | --- | --- | --- |
| 2007-05 to 2014-11 | 1,910 | −0.46 | +0.08 | −0.000277 |
| 2014-12 to 2026-12 | 3,020 | +0.07 | +0.46 | −0.000264 |

The edge did not hold after the source's date, and it did not hold in the paper's own years either. Over 2007–2014, inside the paper's sample, the long-short book lost with a Sharpe ratio of −0.46. After 2014 its Sharpe ratio was +0.07 against the benchmark's +0.46.

**The thesis did not hold.** Both refutations it named came true. The full-sample Sharpe ratio is −0.20, at or below 0, and the mean excess after 2014-11-30 is −0.000264 a period, at or below 0.

The paper's 8.01% a year came from 27 futures with quintile legs. Here each leg holds two of six funds, and two of the six, DBE and USO, both hold crude oil. A probable cause, not checked here, is that six funds' skewness ranks mostly the sector's tail events: oil's crash of March 2020, silver's falls of 2013 and January 2026, and gold's of April 2013. Such a ranking is one fund's last large move, not a lasting preference, so the next month's return does not follow it. The weights by month were not read.

## What it did without

- **A broad cross-section.** Six funds, not the paper's 27 futures, so each leg holds a third of the universe and the sort is coarse.
- **The paper's years.** The funds start in 2006 and 2007, so 1987 to 2006 is not tested.
- **Futures.** The ETFs' daily returns have no roll jumps, but they are not the front-month futures returns that the paper ranks. Yahoo's continuous futures were not used: each roll's jump would enter the skewness.

The `wanted` entry in the spec asks for back-adjusted futures from Norgate Data, which would allow a test on the paper's cross-section and years.

## Literature

- Issue #2030 reviews Fernandez-Perez, Frijns, Fuertes and Miffre (2018), the source of this rule.

**Note, 2026-12-18.** draw-1218204554 added a revision in this family, `commodity-futures-skewness-quarterly`, on sixteen commodity futures held a quarter. The family rerun counts 2 trials, and this unit's record now runs to 2026-12-17. The summary above gives the rerun's numbers. The verdict stays rejected.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.45% | -2.33% |
| Sharpe ratio, net | -0.214 | -0.205 |
| Maximum drawdown | -49.5% | -49.5% |
| Costs, of capital | 23.2% | 21.1% |
| Deflated Sharpe ratio | 0.103 | 0.113 |

The verdict does not change.
