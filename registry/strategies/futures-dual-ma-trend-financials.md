# Daily 50/200-day moving-average trend across five financial futures, in equal slots

Draw `draw-1203094857`: a revise draw for a daily strategy in the futures market. It revises `futures-dual-ma-trend`, and is a new trial in that family. This thesis is committed before any test.

## The claim

The 50/200-day moving-average crossover earns more than three-month Treasury bills after costs and UK tax when it is applied to financial futures (bonds, a currency and equity indices), and when each contract holds a fixed equal slot. Two changes address what failed in `futures-dual-ma-trend`:

- **The universe.** In `futures-dual-ma-trend`, the three physical contracts (`ZW`, `ZS`, `LE`) earned less on the days when their 50-day average was above their 200-day average than on the other days, before costs. The two financial contracts (`6E`, `ZB`) showed a small positive spread. This revision keeps `6E` and `ZB`, drops the physical contracts, and adds the 10-year Treasury note (`ZN`) and the two US equity-index futures (`ES`, `NQ`).
- **The sizing.** In `futures-dual-ma-trend`, the inverse-volatility weights changed each day with the 63-day volatility estimate. Turnover was 1.3% a day, and costs took 146% of the gross Sharpe ratio. This revision gives each held contract a fixed share of 20% (`weights: equal`, `cap: 0.2`), so a weight changes only when a crossover flips, apart from the daily rebalance of price drift. The rest stays in bills.

## The mechanism

Trends in financial futures come from slow adjustment to macro news. Central banks move rates in cycles over many meetings, and bond and currency prices follow those cycles (`ZN`, `ZB`, `6E`). Equity indices fall in long bear markets, such as 2000–2003 and 2008–2009, when earnings and credit cycles turn slowly (`ES`, `NQ`). Investors who rebalance slowly, or hedge late, give the trend follower its return. The long-only rule loses most to holders who stay long through a long fall.

Hurst, Ooi and Pedersen (2017) find trend returns in every decade from 1880 to 2016 in bonds, currencies, equity indices and commodities. Bonds, currencies and equity indices are where the futures are most liquid, and where the repo's costs are lowest.

Why the rule can fail: long-only, the rule earns only the up trends. A falling-rate bond market from 2000 to 2020 and rising equity markets help it, and the 2022 bond fall hurts it only until the crossover flips. The front-month series are not roll-adjusted (#464), so the roll gaps add noise to the averages.

## The sources

- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (reviewed in `docs/literature/century-of-trend-following.md`). It is the main source. Its sample ends in 2016, and it was published in 2017, as the source states the years. So the backtest is split at the end of 2016.
- Szakmary, Shen and Sharma (2010) and Brock, Lakonishok and LeBaron (1992), as cited by `futures-dual-ma-trend` (#1268, #1269).
- `futures-dual-ma-trend`'s own result, which chose this revision. The choice of universe uses that unit's in-sample decomposition, so this trial is not independent of it. The family's deflated Sharpe ratio counts both trials.

## The exact rule

- Tickers: `ZN` (CBOT 10-Year Treasury Note), `ZB` (CBOT 30-Year Treasury Bond), `6E` (CME Euro FX), `ES` (CME E-mini S&P 500) and `NQ` (CME E-mini Nasdaq-100), daily continuous front-month bars from Yahoo Finance.
- Horizon: `daily`. The rule acts once each trading day.
- Parameters: `fast: 50`, `slow: 200`, `cap: 0.2`. These are the parent's averages, unchanged. The cap is 1/5, one slot for each contract.
- Signal (`score`): `price`.
- Condition (`when`): `mean(price, fast) > mean(price, slow)`.
- Sizing: `weights: equal`, `side: long`, `cap: cap`. Each contract in an uptrend holds 20%. The rest is in three-month Treasury bills (`DTB3`).
- Benchmark: `cash` (`DTB3`).
- `family: futures-dual-ma-trend`.

## The result expected, and what refutes it

Expected: mean gross exposure between 50% and 80%, turnover well below the parent's 1.3% a day, costs below one-third of the gross Sharpe ratio (`trading speed` pass), a positive mean excess return over `cash` after costs and UK tax, and a maximum drawdown below 25%. The deflated Sharpe ratio may still fail 0.95, because the family now counts two trials and trend returns since 2010 have been weak (Hurst et al. report a Sharpe ratio of 0.41 for 2010–2016).

Refuted if the mean excess return over `cash` after costs and UK tax is at or below zero, or if costs are above one-third of the gross Sharpe ratio. The `after the source` check refutes the edge after 2016 if the mean excess return after the end of 2016 is at or below zero.
