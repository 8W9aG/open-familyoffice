# Commodity ETFs while US industrial production expands

## Thesis

**Claim.** Holding a five-fund basket of cyclical commodity ETFs (`DBA`, `DBB`, `DBE`, `USO`, and `SLV`) only while US industrial production is expanding year over year earns a higher net Sharpe ratio and a smaller maximum drawdown than buying and holding the same equal-weighted basket.

**Mechanism.** Industrial production (`INDPRO`, total US industrial production index, seasonally adjusted) measures real physical output in manufacturing, mining, and utilities. Base metals (`DBB`), energy (`DBE`, `USO`), agricultural inputs (`DBA`), and silver (`SLV`) are direct physical inputs to production and transport. When industrial output grows year over year, physical demand tightens inventories and supports spot prices and futures roll yields. When industrial output contracts year over year, demand falls, inventories build, and spot losses compound negative roll yields in contango. Passive commodity funds and retail ETF holders stay invested through industrial recessions, absorbing those drawdowns. Stepping into three-month Treasury bills during contractions should avoid the worst industrial downturns.

The main risk to the thesis is timing lag. `INDPRO` is published about two weeks after each month ends and is revised later. Commodity futures markets may price an industrial slowdown or recovery weeks before the 12-month `INDPRO` change crosses zero. If so, the gate will exit after drawdowns begin and re-enter after early-recovery rallies.

**Sources.**

- **Gargano and Timmermann (2014)**, "Forecasting commodity price indexes using macroeconomic and financial predictors", *International Journal of Forecasting* 30(3), pp. 825–843. Sample period: 1947 to 2010 (`sample_end: 2010-12-31`, `published: 2014`). They test macroeconomic predictors, including US industrial production growth, for forecasting commodity spot price indexes and find state-dependent predictability tied to business cycles.
- **Gorton and Rouwenhorst (2006)**, "Facts and fantasies about commodity futures", *Financial Analysts Journal* 62(2), pp. 47–68 (`docs/literature/commodity-futures-facts.md`). Sample period: July 1959 to December 2004, published 2006. They document commodity futures risk premia across business-cycle phases.

The one-month rebalance, the zero-growth cutoff on 12-month `INDPRO` return, and the five NYSE Arca ETFs are this test's choices, not the papers'.

**What the dependency graph says.** In the dependency graph build as of 2020-01-01 (`registry/graphs/suggested-edges.json`), `DBA` has no incoming edges. `DBE` and `USO` each have one monthly Granger edge from euro-area HICP (`fred/CP0000EZ19M086NEST`, lag 5, sign -1), already tested by `dbe-euro-inflation-month-turn` and `uso-euro-inflation-easing`. `DBB` has a monthly edge from Danish three-month rates (`fred/IR3TIB01DKM156N`, lag 3, sign -1) and a daily edge from `EZA` (lag 1, sign +1), already tested by `dbb-danish-rate-easing` and `dbb-follows-eza-weekly`. `SLV` has daily lag-1 positive edges from `NQ=F`, `EEM`, and `QQQ`. None of the five tickers has an incoming edge from `fred/INDPRO`, and none has a `docs/tickers/` report yet. This thesis uses none of those graph edges.

**Rule and parameters.**

- **Universe:** `DBA`, `DBB`, `DBE`, `USO`, and `SLV` (Yahoo Finance daily adjusted prices, regulated NYSE Arca ETFs).
- **Signal:** 12-month return of `fred.INDPRO` (`return(series(fred.INDPRO), year) > $zero`), read point in time from FRED vintages as known on each rebalance date.
- **Parameters:** `year = 12` (12 monthly observations), `zero = 0`.
- **Rebalance:** Monthly, at the start of each month.
- **Sizing:** Equal weights (one fifth in each fund) long when the signal holds, and 100% three-month Treasury bills (`DTB3`) otherwise.
- **Benchmark:** Equal-weighted (`1/N`) buy and hold of the five ETFs.

**Expected result and refutation.** The strategy should beat the `1/N` benchmark on net Sharpe ratio after costs and tax, cut maximum drawdown during industrial contractions (such as 2008–2009 and 2020), and hold its edge after the 2010-12-31 sample end of Gargano and Timmermann (2014). The thesis is refuted if the strategy fails to beat the `1/N` benchmark on net Sharpe ratio, fails the monthly Sharpe-gap test after costs and tax, or lags the benchmark after 2010-12-31.
