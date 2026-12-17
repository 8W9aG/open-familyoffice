# Commodity futures: the same three-month season, less each contract's own mean

Draw `draw-1217164603`: a revise draw for a monthly strategy in the futures market, of `commodity-futures-same-season`. This unit is a new trial in that unit's family (`family: commodity-futures-same-month`), the fifth. The earlier units' results stay published. This thesis was written before any test.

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
