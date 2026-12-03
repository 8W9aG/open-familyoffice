# Daily 50/200-day moving-average trend across five financial futures, in equal slots

Draw `draw-1203094857`: a revise draw for a daily strategy in the futures market. It revises `futures-dual-ma-trend`, and is a new trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** The 50/200-day crossover, on financial futures in fixed equal slots, beats three-month bills after costs and tax.
- **Rule:** Each day, hold 20% in each of ZN, ZB, 6E, ES and NQ whose 50-day average is above its 200-day average, else bills.
- **Result:** Sharpe +0.25 and +3.2% a year, against bills' +1.8% a year, from 2001 to 2026, with a drawdown of 11%; rejected.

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

## The result

The test: `scripts/backtest.py futures-dual-ma-trend-financials`, on Yahoo Finance daily continuous front-month bars for `ZN=F`, `ZB=F`, `6E=F`, `ES=F` and `NQ=F` from 2001-07-06 to 2026-12-03 (6,422 periods), rebalanced each day. Idle capital earns FRED's three-month bill rate (`DTB3`), IBKR costs and UK tax apply, and the benchmark is `cash`.

**Verdict label: rejected.** The deflated Sharpe ratio was **0.552** against 0.95, over the family's 2 trials, and StepM did not reject zero alpha at a 10% family-wise error. The mean excess return over `cash` after costs and UK tax was positive, **+0.000044** a period, so that check passed. Costs took **37%** of the gross Sharpe ratio (`trading speed` warning, over Carver's limit of a third). The look-ahead oracle, position, risk-free rate, tax and regulated-venue checks passed. Warnings: unadjusted futures rolls (#464), a heavy lower tail (Hill exponent 2.83 ± 0.16, #455), and missing days in the Yahoo series.

| Metric | Strategy, net | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +122.5% | +57.3% |
| A year | +3.2% | +1.8% |
| Volatility | 6.2% | 0.1% |
| Sharpe ratio | +0.25 | n/a |
| Max drawdown | −11.4% | −0.0% |

Turnover was 0.82% a day, mean gross exposure 60.9%, and time in market 94.8%. Costs summed to 50% of capital over 25 years.

**After the source (split at 2016-12-31).** The edge held after Hurst, Ooi and Pedersen's sample end. The mean excess over `cash` was +0.000029 a period before the split (3,925 periods, Sharpe +0.36) and +0.000113 a period after it (2,497 periods, Sharpe +0.77).

**Against the parent.** The parent, `futures-dual-ma-trend`, rerun with this trial in its family, made −1.1% a year with a Sharpe ratio of −0.38 and a drawdown of 40%. Its verdict is still rejected. This revision made +3.2% a year with a drawdown of 11%. Both changes moved in the direction expected: the financial contracts trended, and turnover fell from 1.3% to 0.82% a day.

**The thesis held only in part.** The excess after costs and tax was positive, before and after 2016, and the drawdown was below 25%. Exposure was 61%, in the expected range. But the pre-test refutation on costs triggered: they took 37% of the gross Sharpe ratio, over a third. The crossovers flip about 1.5 times a year for each contract, which is about 0.01% turnover a day. So almost all of the 0.82% a day is the daily rebalance of price drift back to 20% slots, not trades from the signal. The equal slots removed the volatility-estimate churn, but not the drift. With two trials in the family, the deflated Sharpe ratio is far from 0.95.

## What it did without

- **A no-trade band.** The grammar has no way to leave a drifted position alone, so the harness trades each slot back to 20% every day. #1640 proposes a `band` field in `sizing`. With it, this rule's costs should fall to near those of its crossovers alone.
- **Back-adjusted futures (#464).** Yahoo's front-month series splice contracts with no roll adjustment, and leave out the carry of `ZN`, `ZB` and `6E`. The roll gaps enter the moving averages and the returns.
- **A longer sample.** The Yahoo series start in 2000, so the backtest covers one long bond rally and two equity bear markets. Hurst, Ooi and Pedersen use 1880–2016.

## Literature issues opened

None. Hurst, Ooi and Pedersen (2017) is reviewed in `docs/literature/century-of-trend-following.md`, and #1268 and #1269 cover the parent's other sources.
