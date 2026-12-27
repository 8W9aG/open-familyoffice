# Commodity currencies lead commodity prices, checked daily

Draw `draw-1203054517`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** The exchange rates of commodity exporters forecast commodity prices.
- **Rule:** Each day, hold DBA, DBB, DBE, USO and SLV in equal shares while the Australian, New Zealand and Canadian dollar basket has risen over 63 days, else bills.
- **Result:** Sharpe +0.05 against the benchmark's +0.08 from 2006 to 2026, with a drawdown of 41% against 72%; rejected.

## The claim

The exchange rates of commodity exporters forecast commodity prices. So hold five commodity ETFs while a basket of three commodity currencies (the Australian, New Zealand and Canadian dollars, against the US dollar) has risen over the last quarter, and hold bills while it has fallen. Checked each day, this keeps more of the commodities' return per unit of risk than holding the five all the time.

## The mechanism

A commodity exporter's currency is priced by a deep, forward-looking market that discounts the future demand for its exports. Commodity prices are set in markets that are thinner and react more slowly to the same news, such as a change in Chinese demand. So the currency moves first, and the commodity follows. Those who lose to the rule are commodity holders who react later to the news that the currency market already priced.

## The sources

- Chen, Y.-C., Rogoff, K. S. and Rossi, B. (2010). Can exchange rates forecast commodity prices? *The Quarterly Journal of Economics*, 125(3), 1145–1194, August 2010. NBER Working Paper 13901, March 2008. Only the abstract was read: "'commodity currency' exchange rates have remarkably robust power in predicting global commodity prices, both in-sample and out-of-sample", and the reverse direction is "notably less robust". The pages that could be read state no sample end, so none is given here. Published: 2010 (the August 2010 issue; the day is not stated verbatim, so the spec gives the year).
- The abstract does not name the currencies, the frequency or the horizon. The choice of AUD, NZD and CAD, the daily check and the one-quarter window are this test's own, not the paper's.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), USO (crude oil) and SLV (silver).
- Signal series: Yahoo Finance's daily closes of `AUDUSD=X`, `NZDUSD=X` and `USDCAD=X`. The basket is AUDUSD × NZDUSD / USDCAD, the product of the three currencies' US-dollar values, so its return is about the sum of their three returns. The grammar has no sum, so the product is the equal-weighted geometric basket.
- Horizon: daily.
- Hold each ticker while `return(basket, lookback) > 0`, with `lookback: 63` daily bars, about one quarter.
- Sizing: equal weights capped at `cap: 0.2`, so each held ticker has a fifth of the book. The signal is the same for all five, so the book is either all in or all in bills.
- Benchmark: the default, 1/N of the five held long.

## The result expected, and what refutes it

Expected: a higher Sharpe ratio than 1/N, with a smaller drawdown, because the basket fell before the commodity crashes of 2008, 2014–2015 and 2020.

Refuted if the Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio is below the harness's level, or the mean excess over 1/N after 2010 is not above 0.

## The result

The test: `scripts/backtest.py commodity-currencies-lead-commodities`, on Yahoo's daily prices from 2006-08-15 to 2026-12-02 (5,107 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.728 against the level 0.95, over 1 trial. StepM does not reject a zero alpha, and the mean excess over the benchmark after costs and tax is −0.000235 a period.

| Metric | Strategy, net | Buy and hold (USO and SLV until the DB funds list) | 1/N of the five, before costs |
| --- | --- | --- | --- |
| Total | +20.3% | +79.6% | |
| A year | +0.9% | +2.9% | +0.4% |
| Volatility | 13.3% | 30.6% | |
| Sharpe ratio | +0.01 | +0.20 | +0.12 |
| Maximum drawdown | −46.5% | −78.2% | −80.2% |

The book was in the market 51% of the days. Its turnover is low (6.6% a day), but costs still take 76% of its Sharpe ratio before costs.

**The thesis did not hold.** The filter halved the volatility and cut the worst drawdown from −78% to −47%, but it kept almost none of the return, so its Sharpe ratio is below both benchmarks'. Each of the refutations in the thesis holds: the Sharpe ratio is below 1/N's, the deflated Sharpe ratio is below the level, and the mean excess is negative.

**After the source.** Split at the publication, 2010-12-31: before it, 1,104 periods with a Sharpe ratio of +0.41 against the benchmark's +0.46. After it, 4,003 periods with +0.03 against +0.19, and a mean excess of −0.021% a period. So there was no edge before the paper either, at this frequency and with these ETFs, and it was worse after.

## What it had to do without

- The paper's own currencies, frequency and horizon: only its abstract was read, so the basket (AUD, NZD and CAD), the daily check and the 63-day window are this test's choices. The paper's main tests are on an index of commodity prices, not on ETFs that hold futures and pay their roll.
- The Chilean peso and the South African rand, which are not registered, and a basket weighted by each country's commodity exports. The grammar has no sum, so the basket is the geometric product of the three.
- DBA, DBB and DBE list in 2007, so the first year holds only USO and SLV.

## Wanted

No dataset is recorded: the free daily exchange rates are already registered, and the test failed on the rule, not on its data.

## Literature

- Issue #1587: review Chen, Rogoff and Rossi (2010).

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.86% | +1.43% |
| Sharpe ratio, net | +0.005 | +0.048 |
| Maximum drawdown | -41.3% | -41.2% |
| Costs, of capital | 128.1% | 116.5% |
| Deflated Sharpe ratio | 0.510 | 0.586 |

The verdict does not change.
