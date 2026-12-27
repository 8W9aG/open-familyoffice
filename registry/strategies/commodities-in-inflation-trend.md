# Commodity ETFs while inflation runs high and their own quarter's trend is up

Draw `draw-1203001156`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-in-inflation`, and it is the second trial of that family. This thesis was written before any test.

## In brief

- **Claim:** High inflation favours commodities, but only those still rising, as CPI lags the commodity cycle.
- **Rule:** At the start of each quarter, hold each of DBA, DBB, DBE, GLD and SLV, a fifth each, while CPI has risen more than 3% over a year and the fund's 63-day return is above zero, else bills.
- **Result:** Sharpe -0.05 against the benchmark's +0.34 from 2005 to 2026, with a drawdown of 25% against 55%; rejected.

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

## The result

The test: `scripts/backtest.py commodities-in-inflation-trend --family`, on Yahoo's daily prices from 2005-04-04 to 2026-12-02 (5,452 periods), with CPI from FRED's vintages, idle cash at the three-month bill rate and UK tax. The parent was rerun beside it, so both are judged over the family's 2 trials. Sharpe ratios are a year's and over the bill rate, as the harness shows them since #1455.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.810 against the level 0.95, over 2 trials. StepM doesn't reject a zero alpha, and the mean excess over 1/N after costs and tax is −0.000380 a period.

| Metric | This revision, net | `commodities-in-inflation`, net | 1/N of the five |
| --- | --- | --- | --- |
| A year | +1.4% | +2.9% | +5.6% |
| Volatility | 7.5% | 12.4% | — |
| Sharpe ratio, over bills | −0.02 | +0.14 | — |
| Max drawdown | −24.6% | −47.4% | −58.7% |
| Deflated Sharpe ratio, 2 trials | 0.810 | 0.889 | — |
| Mean gross exposure | 16.5% | 32.7% | 100% |

- **The exit did what the thesis said in 2008.** From 2008-07-01 to the end of 2008, this revision lost 18.1% against the parent's 38.7%. The weights by quarter were not read here, but a loss half the parent's fits a rule that held most funds through the third quarter and left them on 2008-10-01. Its year 2008 was −3.3%, against the parent's −26.0%.
- **It halved the drawdown.** Its worst, −24.6%, is now from 2026-01-29 to 2026-11-24, not 2008.
- **The trend test cost more than it saved after 2020.** In 2021 to 2026, a quarter's trend turned often while CPI stayed above 3%. The revision left funds after a fall and missed the rebound that followed. Its years 2022, 2023 and 2026 were −3.0%, −1.4% and −6.5%, against the parent's +5.9%, +1.9% and +16.8%. Its 2024 was +11.2%, against the parent's +20.9%.
- From 2009 to 2020, CPI was above 3% only in 2011 and early 2012, so both books held bills for most of those years and earned the same.
- The parent's verdict didn't change: rejected, with its deflated Sharpe ratio now 0.889 over 2 trials, from 0.909 over 1.
- The `after the source` check: the whole run is after Gorton and Rouwenhorst's sample end, 2004. The Sharpe ratio after it, 0.22, is below 1/N's 0.61, and the mean excess over 1/N is below 0. So the edge didn't hold after the source's date.

**The thesis did not hold.** It named a net Sharpe ratio at or below 1/N's as a refutation, and the revision's is below both 1/N's and the parent's. The trend exit made the drawdown smaller, as expected. But a one-quarter trend at a quarterly rebalance whipsaws: it exits after a quarter's fall and reenters a quarter after the rebound. In 2021 to 2026 that cost more than the 2008 exit saved. This is the same result as `commodities-breakeven-trend-confirmed`'s with a 252-day trend: a trend test on top of an inflation signal lowers the drawdown and the return together.

## What it did without

- **A longer history.** The DB funds start in 2007, so the test has 3 inflation regimes: 2005 to 2008, 2011 to 2012, and 2021 to 2026. Futures from before 2007 would add more, and are recorded under `wanted`.
- **Futures.** The DB funds and GLD and SLV carry their own fees and roll costs.
- **Power.** The book is in commodities 30.8% of the time, with a mean gross exposure of 16.5%.

## Literature issues opened

None. Both sources, Gorton and Rouwenhorst (2006) and Moskowitz, Ooi and Pedersen (2012), are reviewed already in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.13% | +1.17% |
| Sharpe ratio, net | -0.052 | -0.048 |
| Maximum drawdown | -25.1% | -24.9% |
| Costs, of capital | 6.0% | 5.1% |
| Deflated Sharpe ratio | 0.258 | 0.266 |

The verdict does not change.
