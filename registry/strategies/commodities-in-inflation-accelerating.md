# Commodity ETFs while inflation is high and still speeding up

Draw `draw-1211145747`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-in-inflation-trend`, and it is the third trial of the family `commodities-in-inflation`. This thesis was written before any test.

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
