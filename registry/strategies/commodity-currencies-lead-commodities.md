# Commodity currencies lead commodity prices, checked daily

Draw `draw-1203054517`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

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
