# Commodity ETFs while inflation is high and still speeding up

Draw `draw-1211145747`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-in-inflation-trend`, and it is the third trial of the family `commodities-in-inflation`. This thesis was written before any test.

## In brief

- **Claim:** High inflation favours commodities only while inflation is still speeding up, as CPI's 3-month pace shows.
- **Rule:** At the start of each quarter, hold DBA, DBB, DBE, GLD and SLV, a fifth each, while CPI rose over 3% in a year and its 3-month rise beats a quarter of that, else bills.
- **Result:** Sharpe -0.04 against the equal-weight book's +0.28 from 2005 to 2026, with a drawdown of 53% against 59%; rejected.

## The claim

High inflation favours commodities while inflation is still speeding up, and not after it has started to slow. At the start of each quarter, hold DBA, DBB, DBE, GLD and SLV, a fifth of the book each, while two tests on US CPI (CPIAUCSL, as known then) pass. CPI has risen more than 3% over its last 12 monthly values, and its rise over the last 3 monthly values is more than a quarter of that 12-month rise. When either test fails, hold bills. The book earns a higher Sharpe ratio than the family's two earlier trials and than 1/N of the five held throughout.

## What failed in the family

- `commodities-in-inflation` held the five while CPI's 12-month change was above 3%. Net Sharpe ratio +0.14 over bills, against 1/N's +0.50. Its drawdown of 47.4% came all from July to December 2008. The 12-month change lags, so the rule held commodities through their collapse.
- `commodities-in-inflation-trend` added an exit on each fund's own 63-day return. The exit halved the 2008 loss. But from 2021 to 2026 a quarter's price trend often changed direction while CPI stayed high. The rule left each fund after a fall and missed the rebound, and its Sharpe ratio fell to −0.02. A price trend at a quarterly rebalance is too noisy.

This revision keeps the parent's regime and replaces the price-trend exit with an exit on CPI itself. The exit reads the recent pace of CPI, which turns sooner than its 12-month change, and is much less noisy than a fund's price over a quarter.

## The mechanism

Energy and food are part of headline CPI. So when commodities fall, the 3-month change of CPI falls within one or two releases, while the 12-month change still holds 9 months of the earlier rise. A 3-month pace below the 12-month pace means inflation is slowing. Gorton and Rouwenhorst show that commodities move with inflation over years, not month to month. So the regime is the right signal to hold commodities, but the end of the regime starts when inflation stops speeding up. The ones who lose are holders who keep commodities on the 12-month figure after inflation has peaked.

The test is on CPI, not on prices that the funds trade on, so it changes direction less often. Each month CPI changes once, and the 3-month pace smooths that change.

Expected in 2008: on 2008-07-01, CPI as known then was May's, whose 3-month pace was above a quarter of its 12-month rise, so the rule holds the five in the third quarter. On 2008-10-01, CPI as known then was August's, whose 3-month pace was about 1.2% against a 12-month rise of about 5.4%, so the rule holds bills in the fourth quarter. These numbers are from memory of the CPI history and are not tested here; the backtest decides.

## The sources

- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: commodity futures' correlation with inflation was 0.45 over 5-year horizons and only 0.01 month to month. Sample end 2004, published 2006, as the family gives them. This stays the spec's `source`, so the backtest splits at the end of 2004, as the family's does.
- FRED's `CPIAUCSL`, read as it was known at each date, from its vintages.
- An interactive search found Neville, Draaisma, Funnell, Harvey and Van Hemert (2021), "The Best Strategies for Inflationary Times", which defines inflation regimes by a rising 12-month CPI. Its page refused automated reads (HTTP 403), so its dates and rule weren't read, and this thesis rests on nothing in it.

## What the dependency graph says

The CPIAUCSL report (`docs/tickers/CPIAUCSL.md`, section 4) says that the latest build has no usable edge from CPI. None of DBA, DBB, DBE, GLD and SLV has a ticker report. So the thesis uses no graph edge.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver).
- Horizon: quarterly.
- Signal: `return(series(fred.CPIAUCSL), months) > $threshold and return(series(fred.CPIAUCSL), quarter) > ratio(return(series(fred.CPIAUCSL), months), $four)`, with `months: 12`, `threshold: 0.03`, `quarter: 3` and `four: 4`. The second test compares the 3-month change with a quarter of the 12-month change, which is the 3-month pace against the 12-month pace, without compounding.
- Sizing: equal weights, long only, each capped at `cap: 0.2`.
- Benchmark: the default, 1/N of the five held long.
- Family: `commodities-in-inflation`. The 3% threshold and the 12 months are the parent's, unchanged. The 3 months match the quarterly horizon, and no other window is tried.

## The result expected, and what refutes it

Expected: the 2008 drawdown is about half the parent's, as in `commodities-in-inflation-trend`. From 2021 to 2026, the rule holds the five in 2021 and early 2022, when inflation sped up, and leaves in late 2022, when it slowed. It doesn't leave and reenter on each quarter's price noise. A net Sharpe ratio above the parent's +0.14 and above 1/N's +0.50.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio, over the family's 3 trials, is below the harness's level. The book is in the market less than the parent's 32.7% of the time, so the test has little power.

## The result

The test: `scripts/backtest.py commodities-in-inflation-accelerating --family`, on Yahoo's daily prices from 2005-01-04 to 2026-12-10 (5,519 periods), with CPI from FRED's vintages, idle cash at the three-month bill rate and UK tax. The two earlier members were rerun beside it, so all three are judged over the family's 3 trials. Sharpe ratios are a year's and over the bill rate.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.263 over 3 trials. The mean excess over 1/N after costs and tax is −0.000388 a period.

| Metric | This revision, net | `commodities-in-inflation`, net | `commodities-in-inflation-trend`, net | 1/N of the five |
| --- | --- | --- | --- | --- |
| A year | +0.9% | +2.8% | +1.3% | +5.4% |
| Sharpe ratio, over bills | −0.05 | +0.14 | −0.04 | +0.28 |
| Max drawdown | −52.9% | −47.4% | −24.6% | −58.7% |
| Deflated Sharpe ratio, 3 trials | 0.263 | 0.589 | 0.278 | — |
| Time in the market | 19.4% | 32.8% | 30.8% | 100% |

- **The 2008 exit didn't happen.** The thesis expected the rule to hold bills from 2008-10-01. It held the five in the first, third and fourth quarters of 2008, and lost 39.9% from 2008-07-01 to the end of the year, against the parent's 38.7%. Its worst drawdown, −52.9%, ran from 2008-03-13 to 2008-12-05. The thesis's figures for August 2008 CPI were from memory, and they were wrong for CPI as known then: the 3-month rise to August was still above a quarter of the 12-month rise. Headline CPI turned down only in the October and November releases, after the commodity crash. So CPI's 3-month pace lags the commodity peak too, by less than the 12-month change but still by a quarter.
- **It did better after 2020.** It held in the third quarter of 2021 to the third quarter of 2022, then left, and earned +0.7% in 2022 against the trend member's −3.0%. Its 2026, +33.2%, was the family's best year, against the parent's +14.3% and the trend member's −8.5%. So a test on CPI changes direction less often than a fund's own quarter, as the thesis said.
- **It is in the market less.** It held commodities 19.4% of the time, against the parent's 32.8%, and missed 2006 (+5.5% against the parent's +28.5%) and 2024 (+8.5% against +20.9%), when inflation was high but slowing.
- From 2013 to 2020, CPI's 12-month rise was below 3%, so all three members held bills and earned the same.
- The earlier members' verdicts didn't change: both are still rejected. Their deflated Sharpe ratios are now 0.589 and 0.278 over 3 trials.
- The `after the source` check: the whole run is after Gorton and Rouwenhorst's sample end, 2004. The Sharpe ratio after it, 0.15, is below 1/N's 0.44, and the mean excess over 1/N is below 0. So the edge didn't hold after the source's date.

**The thesis did not hold.** It named a net Sharpe ratio at or below 1/N's as a refutation, and the revision's is below 1/N's and the parent's. The exit on CPI's own pace didn't whipsaw after 2020, as the price trend did. But it didn't see the 2008 peak either, and that one episode decides the family's result. In this family, every exit tried so far either lags the 2008 peak or whipsaws after 2020. With 3 inflation regimes in the sample, the data can't separate those two errors.

## What it did without

- **A longer history.** The DB funds start in 2007, so the test has 3 inflation regimes. Futures from before 2007 would add the 1970s and 1980s, each with a rise and a slowdown, and are recorded under `wanted`.
- **Futures.** The DB funds and GLD and SLV carry their own fees and roll costs.
- **Power.** The book is in commodities 19.4% of the time, with a mean gross exposure of 16.0%.

## Literature issues opened

- #2704: Neville, Draaisma, Funnell, Harvey and Van Hemert (2021), "The Best Strategies for Inflationary Times". Gorton and Rouwenhorst (2006) is reviewed already in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.91% | +0.95% |
| Sharpe ratio, net | -0.049 | -0.044 |
| Maximum drawdown | -52.9% | -52.9% |
| Costs, of capital | 5.5% | 4.5% |
| Deflated Sharpe ratio | 0.267 | 0.276 |

The verdict does not change.
