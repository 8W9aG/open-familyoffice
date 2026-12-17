# Commodity futures: the same three-month season, less each contract's own mean

Draw `draw-1217164603`: a revise draw for a monthly strategy in the futures market, of `commodity-futures-same-season`. This unit is a new trial in that unit's family (`family: commodity-futures-same-month`), the fifth. The earlier units' results stay published. This thesis was written before any test.

## In brief

- **Claim:** The family's seasonal score less each contract's own five-year mean ranks seasons, not trends, and earns more than bills.
- **Rule:** Each month, hold long the four of sixteen commodity futures whose next three months beat their own five-year mean the most, and short the four lowest.
- **Result:** Return −7.1% a year against bills' +1.8% from 2005 to 2026, Sharpe −0.69, with a drawdown of 86%; rejected.

## What failed in the earlier units

The records below are the reruns of 2026-12-16, on Yahoo's series back-adjusted at each future's stated last trading day (#2836). Each daily Sharpe ratio in the records is below 0.

- `commodity-futures-same-month` ranked eight CME commodity futures each month by the sum of their returns in the same calendar month over the past five years. It held the two highest long and the two lowest short. Rejected.
- `commodity-futures-same-season` used the next three months in place of one month, so that the ranking changed more slowly. Turnover fell from 0.070 to 0.043. Rejected.
- `commodity-futures-same-season-broad` ranked sixteen contracts on the same three-month signal, and held the four highest long and the four lowest short. Rejected. Its daily Sharpe ratio was +0.49 (annualised) before the source's sample end, July 2011, and −1.22 after it.
- `commodity-futures-same-season-inverse-vol` held all sixteen contracts at equal risk. Rejected, with a Sharpe ratio below 0 on both sides of the split.

The three revisions changed the window, the cross-section and the weights. None changed what the score measures. This revision changes the score.

## The claim

The family's score is not a clean seasonal signal. The sum of a contract's returns over one season in each of the past five years is mostly that contract's own average return over those five years. Commodity futures have large, persistent differences in their average returns: a contract in steep contango, such as natural gas, loses in most seasons of most years, because of the roll. So the score ranks the contracts mostly by their five-year return, which is a long-term momentum signal, and only a little by their seasons.

The seasonal signal of Heston and Sadka (2008) and Keloharju, Linnainmaa and Nyberg (2014) is a difference: the return in the same calendar months, against the return in the other months. So this unit subtracts each contract's own mean three-month return over the same five years from its mean return in the season. A contract is long when the next three months were good for it, compared with its other months, not compared with the other contracts' years. The long-short book on that score earns more than bills after costs.

## The mechanism

The mechanism of the edge is the earlier units'. Commodities have calendars that do not move from year to year: planting and harvest, the driving and heating seasons, and the hog and cattle cycles. Hedgers trade on that calendar, and they pay the speculators who take the other side a premium at the times that they trade. The traders who lose to the rule are the seasonal hedgers, who pay for an insurance that they need.

The revision removes a second signal that the score carried with it:

- **The five-year return.** Over five years, the contracts' average returns differ by much more than their seasons do. The score summed 5 three-month windows from a span of 20 such windows, so a contract that lost 40% over five years got a low score in each season. The book then held, month after month, mostly the same longs and shorts: the contracts with the best and the worst five years.
- **Long-term reversal.** Asness, Moskowitz and Pedersen (`docs/literature/value-momentum-everywhere.md`) measure value in commodities as the log of the average spot price 4.5 to 5.5 years ago over today's price: about the negative of the five-year change. Their commodity value factor has a Sharpe ratio of 0.31, gross of costs (Table I). So the five-year return that the family's score carried is a bet against value. That can explain a part of the family's losses, which had nothing to do with seasons.
- **Within each contract.** With the mean subtracted, each contract's score has a mean near 0 over the calendar. A contract is long in its good seasons and short in its bad ones, whatever its five-year trend. The book's legs then turn with the calendar, and not with the trend.

There are reasons to expect less:

- The family's edge was there before 2011 and not after it. A cleaner signal can't bring back an edge that the market now prices.
- Five years give five returns for each season. The mean of the other months is less noisy, but the season's own mean stays noisy.
- Turnover can rise. A signal that turns with the calendar changes the legs more often than a signal that follows the five-year trend.
- The ranking compares scores across contracts. A volatile contract has scores far from 0 in both directions, so it is in the legs more often than a quiet one.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. <https://www.nber.org/papers/w20815>. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". The main source, as for the earlier units. The NBER page gives the issue date as "December 2014". The broad unit read the working paper's PDF: its commodity data "cover the period January 1970 through July 2011". So the sample end is 2011-07-31, and the harness splits the backtest there. The subtraction of the contract's own mean is this unit's own change, which follows the same-month against other-month contrast of the seasonal literature. It is not the source's commodity rule.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere (`docs/literature/value-momentum-everywhere.md`). Commodity value as about the negative of the five-year price change.
- The earlier units' records, `backtests/commodity-futures-same-month.json`, `backtests/commodity-futures-same-season.json`, `backtests/commodity-futures-same-season-broad.json` and `backtests/commodity-futures-same-season-inverse-vol.json`.

## What the dependency graph says

The latest build has no usable edge for `CL`, `HO`, `PL`, `SB` or `ZC` (section 4 of each one's report in `docs/tickers/`). The other eleven contracts have no report. The thesis uses no edge of the graph.

## The exact rule

- Tickers: the broad unit's sixteen. `CL`, `NG`, `HO` (energy), `GC`, `SI`, `HG`, `PL` (metals), `ZC`, `ZW`, `ZS` (grains), `LE`, `HE` (livestock), and `KC`, `SB`, `CT`, `CC` (softs). Yahoo Finance's continuous front-month series, back-adjusted by the harness, on weekday bars.
- Season: the family's. For each year k from 1 to 5, the return over 63 bars that started 252·k bars ago: `lag(return(price, 63), 252·k − 63)`. The sum S of the five returns, written with `difference` as before.
- Own mean: M, the mean of the contract's rolling 63-bar return over 1,009 bars, lagged by 189 bars. Those are the 63-bar windows that start from 1,260 bars ago to 252 bars ago, so M covers the same five years as the five seasons.
- Score: S / 5 − M, written as `difference(ratio(S, value(five)), M)`. That is the mean season return less the mean three-month return of the same five years.
- Sizing: the broad unit's. `long_short`, top 4, equal weights. 12.5% long in each of the four highest scores and 12.5% short in each of the four lowest. Gross exposure 1.
- Rebalance: monthly, at the start of the month.
- Parameters: `season: 63`, `lag1: 189`, `lag2: 441`, `lag3: 693`, `lag4: 945`, `lag5: 1197`, `holdings: 4` and `zero: 0`, as in the broad unit, and `five: 5` and `span: 1009` for the subtraction. The score is the one change from the broad unit. One trial, the fifth in the family.
- Benchmark: `cash` (the bill rate), because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a correlation between this book's daily returns and the broad unit's well below 1, because the legs no longer follow the five-year return. A mean return above bills after costs, with an annualised Sharpe ratio between 0 and 0.3.
- **Refuted:** a mean excess return over bills at or below 0 after costs, or a mean excess after the source's sample end, July 2011, that isn't above 0 (the harness's `after the source` check).

## The test

`uv run python scripts/backtest.py commodity-futures-same-season-own-mean`, on Yahoo Finance's daily continuous front-month series for the sixteen contracts, back-adjusted at each future's stated last trading day (#2836). The record runs from 2005-02-02 to 2026-12-16 (5,510 days), the span of the broad unit. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half a spread estimated from each bar's range (#1175), and shorts pay the default borrow fee. The tax rules don't cover shorts, so the result is before tax. The benchmark is cash. It is the fifth trial in the family, so `scripts/backtest.py commodity-futures-same-season-own-mean --family` ran all five members again. Each record now counts five trials. No earlier unit's verdict changed.

## The result

**Rejected.** The record is `backtests/commodity-futures-same-season-own-mean.json`.

| | This unit, net | `commodity-futures-same-season-broad`, net |
|---|---|---|
| Return a year | −7.1% | −9.4% |
| Sharpe ratio | −0.69 | −0.86 |
| Volatility a year | 12.4% | 13.0% |
| Max drawdown | −85.7% | −92.3% |
| Turnover (the record's `turnover`) | 0.048 | 0.045 |
| Mean return a year, before 2011-08 | +1.1% | +5.8% |
| Mean return a year, from 2011-08 | −9.8% | −15.3% |

- The deflated Sharpe ratio is 0.000 over 5 trials, against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over bills is −0.033% a day. The drawdown of 86% is over the cap of 50%.
- **The subtraction changed the book less than the thesis expected.** The correlation of this book's daily returns with the broad unit's is 0.77 over 5,510 common days. So the two books held mostly the same legs, and the five-year trend was not most of the family's score, as the thesis said it was. This test did not measure the two parts of the score apart.
- **The loss is smaller, and it is still a loss.** The loss a year fell from 9.4% to 7.1%, and the drawdown from 92% to 86%. Turnover rose a little, from 0.045 to 0.048, as the thesis said it could. The trading-speed check says that costs take 308% of the Sharpe ratio before costs. So before costs the book earned a little, and costs turned that into a large loss.
- **After the source.** The harness split the backtest at the source's sample end, 2011-07-31. Before it (1,641 days), the book had a Sharpe ratio of +0.10 and a mean excess over bills of −0.004% a day. After it (3,869 days), a Sharpe ratio of −0.78 and a mean excess of −0.046% a day. The broad unit earned more before the split (+5.8% a year against +1.1%), so the subtraction took away a part of what earned money before 2011 too.
- **The thesis did not hold.** The mean excess after costs is below 0, and the mean excess after the source's sample end is below 0. The correlation with the broad unit is not well below 1.

Across the five members, the family's result does not change. On the back-adjusted series, the seasonal signal in commodity front months earned little or nothing before costs, and lost after costs, most of all after 2011. The window, the cross-section, the weights and now the score each changed the size of the loss, not its sign.

## What it had to do without

- **Prices of traded contracts.** The harness back-adjusts Yahoo's continuous series at each future's stated last trading day (#2836), but Yahoo's own roll day is not stated. A roll gap that falls in the same months each year can still look like a seasonal return.
- **The source's cross-section.** Sixteen contracts, against the source's 24.
- **The source's rule.** The source ranks on one calendar month over all past years. This unit keeps the family's three-month window over five years, and its four extremes, so that it changes one thing from the broad unit.
- **Bars as a calendar.** The lag of 252·k − 63 bars stands for "the same three months k years ago". Holidays and the count of trading days in a year move it by a few days over five years.

## Datasets that would make it better

`wanted` in the YAML lists Norgate Futures: back-adjusted continuous contracts with a stated roll and the deferred months, so that the signal reads returns of traded contracts, and the cross-section can be wider.

## Literature issues

No new source. The sources are open already, or have a page:

- #1651: Keloharju, Linnainmaa and Nyberg (2016), *Return seasonalities*.
- #1652: Heston and Sadka (2008), *Seasonality in the cross-section of stock returns*.
- `docs/literature/value-momentum-everywhere.md`: Asness, Moskowitz and Pedersen (2013).
