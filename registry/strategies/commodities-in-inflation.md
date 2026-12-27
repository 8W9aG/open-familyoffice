# Commodity ETFs only while inflation runs high

Draw `draw-1202102132`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** Commodities do well when inflation is high, and inflation regimes last for years.
- **Rule:** At the start of each quarter, hold DBA, DBB, DBE, GLD and SLV in equal shares while US CPI has risen more than 3% over the past year, else bills.
- **Result:** Sharpe +0.13 against the benchmark's +0.34 from 2005 to 2026, with a drawdown of 47% against 55%; rejected.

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

## The result

The test: `scripts/backtest.py commodities-in-inflation`, on Yahoo's daily prices from 2004-11-19 to 2026-12-01 (5,542 periods), with CPI from FRED's vintages, idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.909 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over the benchmark after costs and tax is −0.000302 a period.

| Metric | Strategy, net | 1/N of the five, from each listing |
| --- | --- | --- |
| A year | +2.8% | +5.3% |
| Volatility | 12.4% | |
| Sharpe ratio | +0.29 | +0.38 |
| Max drawdown | −47.4% | −58.7% |

The book held commodities 32.5% of the time. Costs came to 5.8% of capital.

**The thesis did not hold.** It named a net Sharpe ratio at or below 1/N's as a refutation, and 0.29 is below 0.38. The drawdown was smaller than 1/N's, but not by much: −47.4%, all of it from 2008-07-02 to 2008-12-05. Inflation as known then was still above 3% until late 2008, so the rule held commodities through their collapse in the second half of 2008. In 2008, at least, inflation lagged the commodity cycle: it was still high at the peak, when commodities were about to fall. Timing commodities on it held them late, consistent with the paper's monthly correlation of 0.01.

## What it did without

- **A faster inflation signal.** CPI is published a month or so late, and its 12-month change moves slowly. Market inflation expectations, such as FRED's `T10YIE`, would move sooner.
- **Futures.** The DB funds and GLD and SLV carry their own fees and roll costs.
- **Power.** A handful of regime switches in 19 years.

## Literature issues opened

None. Its source is reviewed already.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.64% | +2.67% |
| Sharpe ratio, net | +0.124 | +0.126 |
| Maximum drawdown | -47.5% | -47.5% |
| Costs, of capital | 6.6% | 5.5% |
| Deflated Sharpe ratio | 0.570 | 0.576 |

The verdict does not change.
