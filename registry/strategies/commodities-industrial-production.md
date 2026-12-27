# Commodity ETFs while US industrial production expands

## In brief

- **Claim:** Holding five cyclical commodity ETFs only while US industrial production expands year over year should beat buying and holding them.
- **Rule:** Each month, hold DBA, DBB, DBE, USO, and SLV in equal shares while 12-month INDPRO growth is positive, else three-month Treasury bills.
- **Result:** Sharpe +0.03 against the benchmark's +0.09 from 2006 to 2026, with a drawdown of 66.3% against 75.0%; rejected.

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

## Test and result

The harness tested `commodities-industrial-production` from `2006-05-02` to `2026-12-18` (5,192 daily periods, `backtests/commodities-industrial-production.json`). The verdict is **rejected**.

| Metric | Strategy (net) | Benchmark (monthly-reset 1/N) | Un-reset 1/N |
| --- | ---: | ---: | ---: |
| Annualised return | +0.9% | +1.4% | -0.3% |
| Total return | +20.6% | +33.8% | - |
| Volatility | 16.6% | 20.5% | - |
| Sharpe ratio | +0.03 | +0.09 | +0.00 |
| Sortino ratio | +0.05 | +0.12 | - |
| Maximum drawdown | -66.2% | -74.9% | -80.4% |

The thesis failed. The strategy was invested 75.9% of the time (3,941 of 5,192 periods) and fell behind the benchmark after costs and UK tax. Its monthly Sharpe ratio over bills lagged the benchmark by `-0.0465` (one-sided `p = 0.7866` over 248 months), and its maximum drawdown of `66.2%` breached the `50%` cap. Against random timing at the same 75.9% exposure, it ranked at the 26.1st percentile (`null p = 0.739`), showing no timing edge.

The strategy passed the look-ahead oracle and position checks. It failed deflated Sharpe ratio (`DSR 0.561` against `0.95` over 1 trial), StepM, excess after costs and tax, maximum drawdown, and pool candidate (`in-market PSR 0.578` against `0.95`).

**After the source.** Split at the `2010-12-31` sample end of Gargano and Timmermann (2014), the edge appeared only before the split and vanished afterward. Before `2010-12-31` (1,177 periods), the strategy earned a Sharpe ratio of `+0.60` against the benchmark's `+0.18` (mean excess `+0.024%` a period), aided by stepping aside during the 2008–2009 contraction. After `2010-12-31` (4,015 periods), its Sharpe ratio fell to `-0.01` against the benchmark's `+0.17` (mean excess `-0.013%` a period). In post-2010 cycles, the lagged 12-month `INDPRO` cutoff exited too late during drawdowns and stayed out during early-recovery rallies.

## Limitations and wanted data

- **Short ETF history and staggered listings.** `USO` and `SLV` start in May 2006, while `DBA`, `DBB`, and `DBE` list in January 2007. That covers only two major US industrial recessions. Continuous back-adjusted commodity futures from Norgate Data (recorded under `wanted`) would add the 1981, 1990, and 2001 contractions.
- **US-only industrial output.** `INDPRO` tracks US production alone, while global demand for base metals and crude oil depends heavily on China and emerging Asia. A point-in-time global industrial production index (recorded under `wanted`) would test whether world output is a cleaner demand gate.

## Literature issues

- Opened `#3802` to review Gargano and Timmermann (2014), "Forecasting commodity price indexes using macroeconomic and financial predictors".
- Gorton and Rouwenhorst (2006) is already reviewed in `docs/literature/commodity-futures-facts.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-21, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.86% | +0.94% |
| Sharpe ratio, net | +0.031 | +0.035 |
| Maximum drawdown | -66.3% | -66.3% |
| Costs, of capital | 10.5% | 9.2% |
| Deflated Sharpe ratio | 0.556 | 0.564 |

The verdict does not change.
