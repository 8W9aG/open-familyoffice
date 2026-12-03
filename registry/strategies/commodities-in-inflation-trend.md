# Commodity ETFs while inflation runs high and their own quarter's trend is up

Draw `draw-1203001156`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-in-inflation`, and it is the second trial of that family. This thesis was written before any test.

## The claim

High inflation is a regime in which commodities tend to do well, but CPI lags the commodity cycle. So a fund that is in the regime and is also still rising over the last quarter is worth holding, and a fund that has already turned down is not. At the start of each quarter, hold each of the five commodity ETFs, a fifth of the book each, while US CPI has risen more than 3% over the past year and the fund's own 63-day return is above 0. A fund that fails either test leaves its fifth in bills. The book earns a higher Sharpe ratio than its parent and than holding the five throughout.

## What failed in the parent

`commodities-in-inflation` held the five whenever CPI's 12-month change, as known then, was above 3%. Its net Sharpe ratio was 0.29 against 1/N's 0.38, and its deflated Sharpe ratio 0.909. Its whole drawdown, −47.4%, came from 2008-07-02 to 2008-12-05. CPI as known then stayed above 3% until late 2008, so the rule held commodities through their collapse. Inflation was high at the commodity peak, when commodities were about to fall. This revision keeps the inflation regime and adds an exit that moves with the commodities themselves.

## The mechanism

Commodity prices are part of what inflation measures, so a high-inflation regime is one in which their prices have been rising, and the regime lasts for years. But the regime ends after commodities turn, because CPI is published late and its 12-month change moves slowly. A fund's own return over the last quarter turns at once. Time-series momentum in commodity futures persists for 1 to 12 months, so a fund that has fallen over the last quarter tends to keep falling over the next. The ones who lose are the holders who keep commodities on a stale inflation signal, and the late sellers that trend followers sell ahead of.

A one-quarter lookback, and not the paper's 12 months, is a choice. It matches the quarterly horizon. The sibling family `commodities-breakeven-trend-confirmed` used a 252-day trend and lost more by its late reentry after 2008 than it saved. That is a reason to choose a shorter window here, and it makes this choice informed by an earlier result. The family's deflated Sharpe ratio counts this trial.

## The sources

- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: commodity futures' correlation with inflation was 0.45 over 5-year horizons and only 0.01 month to month. Sample end 2004, published 2006, as the parent gives them. This stays the spec's `source`, so the backtest splits at the end of 2004, as the parent's does.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: in each of 24 commodity futures, the sign of the past return predicts the next month's, and the persistence lasts 1 to 12 months. Its sample runs from 1965 to 2009.
- FRED's `CPIAUCSL`, read as it was known at each date, from its vintages.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver). The DB funds start in 2007.
- Horizon: quarterly.
- Signal, for each fund: `return(series(fred.CPIAUCSL), months) > $threshold and return(price, trend) > $zero`, with `months: 12`, `threshold: 0.03`, `trend: 63` daily bars and `zero: 0`.
- Sizing: equal weights, long only, each capped at `cap: 0.2`, so a fund that fails leaves its fifth in bills.
- Benchmark: the default, 1/N of the five held long.
- Family: `commodities-in-inflation`.

The 3% threshold and the 12 months are the parent's, unchanged.

## The result expected, and what refutes it

Expected: in 2008, the rule holds most funds through the third quarter, since on 2008-07-01 their last quarter was up, but it is out of most of them from 2008-10-01. So the 2008 drawdown is about half the parent's. In 2022, it leaves each fund once its quarter turns down. A net Sharpe ratio above the parent's 0.29 and above 1/N's 0.38.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio, over the family's 2 trials, is below the harness's level. The book is in the market less than the parent's 32.5% of the time, so the test has even less power than the parent's.
