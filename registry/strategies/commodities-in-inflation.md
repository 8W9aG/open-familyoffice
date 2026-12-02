# Commodity ETFs only while inflation runs high

Draw `draw-1202102132`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## The claim

Commodities do well when inflation is high, and inflation regimes last for years. So at the start of each quarter, hold five commodity ETFs in equal shares while US CPI has risen more than 3% over the past year, and bills otherwise. The book earns a higher Sharpe ratio than holding the five throughout, with a smaller drawdown.

## The mechanism

Commodity prices are part of what inflation measures, and commodity futures are claims on goods whose prices rise with it, so they hedge inflation where stocks and bonds don't. High inflation tends to persist for several years. A rule that holds commodities only in those years keeps their best stretches and avoids the long disinflationary declines, such as 2011 to 2020. The ones who lose are holders of commodities through the long spells of low inflation, when they earn little.

## The sources

- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`. Commodity futures' correlation with inflation was 0.45 over 5-year horizons, but only 0.01 month to month. So the link is long-horizon, and a quarterly rule rests on inflation regimes persisting, which the paper doesn't test.
- FRED's `CPIAUCSL`, read as it was known at each date, from its vintages (#1074, #1102, #1128).

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver). The DB funds start in 2007.
- Horizon: quarterly.
- Signal: hold while `return(series(fred.CPIAUCSL), months) > $threshold`, with `months: 12` and `threshold: 0.03`, CPI's change over its last 12 monthly values as known then.
- Sizing: equal shares of the five, long only, else bills.
- Benchmark: the default, 1/N of the five held long.

The 3% threshold is this thesis's choice, about the Fed's 2% target plus a point, not tuned.

## The result expected, and what refutes it

Expected: on FRED's current values, checked before the test on the signal only, CPI's 12-month change was above 3% from 2007-10 to 2008-10, 2011-04 to 2012-01, 2021-04 to 2024-05, and in short spells in 2025 and 2026. The rule reads CPI as known then, a month or so later, so it holds commodities in roughly those spells and bills in the rest. A net Sharpe ratio above 1/N's, and a drawdown much smaller.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio is below the harness's level. With few regime switches in 19 years, the test has little power.
