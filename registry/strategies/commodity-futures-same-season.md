# Commodity futures: the same three-month season in past years

Draw `draw-1203201159`: a revise draw for a monthly strategy in the futures market, of `commodity-futures-same-month`. This unit is a new trial in that unit's family (`family: commodity-futures-same-month`). The earlier unit's result stays published. This thesis was written before any test.

## In brief

- **Claim:** Ranking commodity futures on the same three-month season of past years keeps the seasonal edge at a lower cost than one month.
- **Rule:** Each month, hold long the two of eight CME commodity futures with the highest five-year return over the next three months, and short the two lowest.
- **Result:** Return −0.7% a year against bills' +1.8% from 2005 to 2026, Sharpe −0.09, with a drawdown of 63%; rejected.

## What failed in the earlier unit

`commodity-futures-same-month` ranked eight CME commodity futures each month by the sum of their returns in the same calendar month over the past five years. It held the two highest long and the two lowest short. It was rejected: −5.6% a year against bills' +1.8%, Sharpe −0.42. Its record says that **costs decided the sign**. Costs took 260% of the Sharpe ratio before costs, so before costs the Sharpe ratio was small and positive, about +0.26. The book turned over about 7% of its capital a day, about 1.5 times its capital each month: the ranking of one month in past years has little to do with the ranking of the next month, so each month the book replaced most of its legs.

## The claim

The seasonal signal has a small edge, and a signal that changes more slowly keeps that edge at a lower cost. So at the start of each month, rank the same eight contracts by the sum of their returns over the **next three calendar months** in each of the past five years, in place of the next one month. Hold the two highest long and the two lowest short, in equal shares, for the month. The windows of two consecutive months share two of their three months, so the ranking changes less from month to month, and the book trades less. This long-short book earns more than bills after costs.

## The mechanism

The mechanism is the earlier unit's. Commodities have calendars that do not move from year to year: planting and harvest for corn, wheat and soybeans, the US driving season for crude oil, the grilling season and the feedlot cycle for live cattle. Hedgers trade on that calendar and pay the speculators who take the other side a premium at the times that they trade. These seasons are longer than one month: a harvest, a driving season and a grilling season each last for some months. So a three-month window measures the season that the mechanism names, with three times as many returns from each past year, and less of the noise of one month.

The traders who lose to the rule are the seasonal hedgers, who pay the premium for an insurance that they need.

There are reasons to expect less. A three-month window mixes the month held with the two months after it, which the book doesn't hold this month. If the edge is in the exact calendar month, as Heston and Sadka find for stocks, a wider window dilutes it. And the earlier unit's other limits stay: Yahoo's unadjusted continuous series and its unstated roll (#464), and a cross-section of eight contracts.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. <https://www.nber.org/papers/w20815>. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". This is the main source, as for the earlier unit. The NBER page gives the issue date as "December 2014", and states no sample end. So the spec gives only the year of publication, 2014, and the harness splits the backtest at the end of 2014. The three-month window is this unit's own change, not the source's rule.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks.
- The earlier unit's record, `backtests/commodity-futures-same-month.json`, for the cost and turnover that this revision addresses.

## The exact rule

- Tickers: `CL`, `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS` and `LE`, Yahoo Finance's continuous front-month series, on weekday bars, as in the earlier unit.
- Signal: for each year k from 1 to 5, the return over 63 bars that started 252·k bars ago. That is `lag(return(price, 63), 252·k − 63)`: the return over the three months that start at this month, k years ago. The score is the sum of the five returns, written with `difference` as in the earlier unit: a + b is `difference(a, difference(0, b))`.
- Sizing: `long_short`, top 2, equal weights. 25% long in each of the two highest scores and 25% short in each of the two lowest. Gross exposure 1.
- Rebalance: monthly, at the start of the month.
- Parameters: `season: 63`, `lag1: 189`, `lag2: 441`, `lag3: 693`, `lag4: 945`, `lag5: 1197`, `holdings: 2`, `zero: 0`. The window of three months is the one change. The rest are the earlier unit's values. One trial, the second in the family.
- Benchmark: `cash` (the bill rate), because the book is long-short.

## The result expected, and what refutes it

- **Expected:** turnover about half of the earlier unit's, or less, and a mean return above bills after costs, with a Sharpe ratio between 0 and 0.3.
- **Refuted:** a mean excess return over bills at or below 0 after costs, or a mean excess after the end of 2014 that isn't above 0 (the harness's `after the source` check). If turnover doesn't fall to well below the earlier unit's, the mechanism for the revision is refuted too, whatever the return.

## The test

`uv run python scripts/backtest.py commodity-futures-same-season`, on Yahoo Finance's daily continuous front-month series for the eight contracts. The record runs from 2005-10-04 to 2026-12-03 (5,332 days), the same span as the earlier unit. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half a spread estimated from each bar's range (#1175), and shorts pay the default borrow fee. The tax rules don't cover shorts, so the result is before tax. The benchmark is cash. It is the second trial in the family, so `scripts/backtest.py commodity-futures-same-season --family` ran both members again. Each record now counts two trials. The earlier unit's verdict did not change.

## The result

**Rejected.** The record is `backtests/commodity-futures-same-season.json`.

| | This unit, net | `commodity-futures-same-month`, net | Bills |
|---|---|---|---|
| Return a year | −0.7% | −5.6% | +1.8% |
| Sharpe ratio | −0.09 | −0.42 | — |
| Volatility a year | 15.0% | 15.0% | — |
| Max drawdown | −62.6% | −78.3% | — |
| Turnover (the record's `turnover`) | 0.047 | 0.071 | — |
| Costs' share of the Sharpe ratio before costs | 97% | 260% | — |

- The deflated Sharpe ratio is 0.164 over 2 trials, against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over bills is −0.005% a day.
- **The revision did what it was for, but not enough.** Turnover fell by a third, not by half as expected. The trading-speed check says that costs take 97% of the Sharpe ratio before costs, against 260% for the earlier unit. So the three-month window lost less to costs, and the loss after costs was less than one-seventh of the earlier unit's. But the mean excess over bills is still below 0 after costs.
- **After the source.** Before the split at the end of 2014 (2,333 days), the book had a Sharpe ratio of +0.52 and a mean excess over bills of +0.023% a day. After it (2,999 days), it had a Sharpe ratio of −0.31 and a mean excess of −0.028% a day. So the seasonal edge was there before the source was published, and it did not hold after it. That is the pattern of an edge that was traded away after publication, or of an edge that was only in the sample.
- **The thesis did not hold.** The mean excess after costs is below 0, and below 0 after the source's date. Turnover fell, but not to well below half of the earlier unit's, so the expected turnover was not reached either.
- The `costs` metric, costs as a share of the starting capital, is higher here (2.58 against 1.58). That is because this book lost less, so it traded more dollars. It is not a sign of more trading.

## What it had to do without

- **A stated roll.** Yahoo's continuous series rolls on its own day and is unadjusted (#464). Most contracts roll in the same months each year, so a roll gap can look like a seasonal return, in the signal and in the result.
- **A wide cross-section.** Eight contracts, two long and two short. The source's sorts are on a broader set of commodities.
- **The source's rule.** The source's commodity test wasn't read (the journal's page refused the fetch for the earlier unit). The three-month window is this unit's own change.
- **Bars as a calendar.** The lag of 252·k − 63 bars stands for "the same three months k years ago". Holidays and the count of trading days in a year move it by a few days over five years.

## Datasets that would make it better

`wanted` in the YAML lists Norgate Futures: back-adjusted continuous contracts with a stated roll and the deferred months, so the signal would read returns with no roll gap, and the cross-section could be wider.

## Literature issues

No new source. The sources are open already:

- #1651: Keloharju, Linnainmaa and Nyberg (2016), *Return seasonalities*.
- #1652: Heston and Sadka (2008), *Seasonality in the cross-section of stock returns*.
