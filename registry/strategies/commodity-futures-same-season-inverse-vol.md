# Commodity futures in the same three-month season as past years, the whole cross-section at equal risk

Draw `draw-1204223115`: a revise draw for a monthly strategy in the futures market, on `commodity-futures-same-month`. That unit's family has three members, and all three were rejected. This is the fourth trial in the family. This thesis was written before any test.

## In brief

- **Claim:** The commodity seasonal edge shows when the book holds all sixteen futures at equal risk, not the extremes at equal capital.
- **Rule:** Each month, hold long every commodity future with a five-year return over the next three months above the mean, and short every one below it, weighted by inverse volatility.
- **Result:** Return −0.8% a year against bills' +1.8% from 2005 to 2026, Sharpe −0.29, with a drawdown of 28%; rejected.

## What failed in the earlier units

- `commodity-futures-same-month` ranked eight CME commodity futures each month by the sum of their returns in the same calendar month over the past five years, and held the two highest long and the two lowest short. Rejected: −5.6% a year against bills' +1.8%, Sharpe −0.42. Costs took 260% of its Sharpe ratio before costs.
- `commodity-futures-same-season` used the next three months in place of one, so that the ranking changed more slowly. Costs took 97% of the Sharpe ratio before costs. Rejected: −0.7% a year, Sharpe −0.09.
- `commodity-futures-same-season-broad` ranked sixteen contracts on the same three-month signal, and held the four highest long and the four lowest short in equal shares. Rejected: +0.8% a year in its record run again for this unit, Sharpe −0.01. Its Sharpe ratio was +0.70 before the source's sample end (July 2011) and −0.10 after it. Its volatility fell only from 15.0% to 13.5% a year, not to the 10% that its thesis expected. Its write-up says why: contracts in one sector move together, and a leg of four can come from one sector.

Its write-up also says that a fourth trial needs a different kind of change, such as prices with a stated roll. No registered free dataset gives that (`registry/README.md`, #221): Norgate Futures and Databento are paid. So this trial makes a different kind of change that the data permits: it changes how the book holds the signal, not the signal.

The three books held equal shares of a few contracts. In equal shares, the most volatile contracts decide the result. Natural gas moves about 50% a year, and gold about 15%. A 12.5% share of natural gas carries about three times the risk of a 12.5% share of gold. So the broad unit's legs were mostly bets on its two or three most volatile contracts, whatever the ranking said about the rest.

## The claim

The seasonal signal across sixteen commodity futures earns more than bills when the book holds every contract at an equal share of risk, in place of the extremes at equal shares of capital. So each month, rank the sixteen contracts by the broad unit's three-month seasonal score. Hold every contract above the cross-section's mean long and every contract below it short, each weighted by the inverse of its volatility over the past 63 bars. This long-short book has a lower volatility than the broad unit's 13.5% a year, and it earns more than bills after costs.

## The mechanism

The mechanism of the edge is the earlier units'. Commodities have calendars that do not move from year to year: planting and harvest, the driving and heating seasons, the hog and cattle cycles. Hedgers trade on that calendar, and they pay the speculators who take the other side a premium at the times that they trade. The traders who lose to the rule are the seasonal hedgers, who pay for an insurance that they need.

The revision is about noise, not about the edge:

- **All the cross-section.** The source sorts on the whole cross-section, and a signal that is small for each contract shows best in an average over many. Sixteen contracts in the book, in place of eight, average more of each contract's own news away.
- **Equal risk.** Inverse-volatility weights give each contract about the same share of the book's risk. So the quiet contracts, such as gold, corn and live cattle, count as much as natural gas and cocoa. A small common edge then has more independent bets to show in.
- **Costs.** A contract that crosses the mean moves from a long to a short share, but most months most contracts stay on their side. The shares change by smaller steps than the broad unit's swaps of a whole 12.5% leg. Turnover should be at or below the broad unit's 0.045.

There are reasons to expect less:

- The family's edge was there before 2011 and not after it. A different book can't bring back an edge that the market now prices.
- Weights that follow volatility give more of the book to the quiet contracts. If the seasonal premium is largest in the volatile contracts, such as natural gas, the book holds less of it.
- Contracts near the mean have scores close to it, so they add noise and costs and little signal.
- Yahoo's continuous series rolls on an unstated day and is unadjusted (#464). A roll gap that repeats in the same months each year can look like a seasonal return. This revision does not fix that.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. <https://www.nber.org/papers/w20815>. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". The main source, as for the earlier units. The NBER page gives the issue date as "December 2014". The broad unit read the working paper's PDF: its commodity data "cover the period January 1970 through July 2011". So the sample end is 2011-07-31, and the harness splits the backtest there.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks.
- The earlier units' records, `backtests/commodity-futures-same-month.json`, `backtests/commodity-futures-same-season.json` and `backtests/commodity-futures-same-season-broad.json`.

## The exact rule

- Tickers: the broad unit's sixteen. `CL`, `NG`, `HO` (energy), `GC`, `SI`, `HG`, `PL` (metals), `ZC`, `ZW`, `ZS` (grains), `LE`, `HE` (livestock), and `KC`, `SB`, `CT`, `CC` (softs). Yahoo Finance's continuous front-month series, on weekday bars.
- Signal: the broad unit's. For each year k from 1 to 5, the return over 63 bars that started 252·k bars ago: `lag(return(price, 63), 252·k − 63)`. The score is the sum of the five returns, written with `difference`.
- Sizing: `long_short` with no `top`, so every contract above the mean of the sixteen scores is long and every contract below it is short. Weights `inverse_volatility` over 63 bars. Half the gross long and half short. Gross exposure 1.
- Rebalance: monthly, at the start of the month.
- Parameters: `season: 63`, `lag1: 189`, `lag2: 441`, `lag3: 693`, `lag4: 945`, `lag5: 1197`, `zero: 0`, as in the broad unit, and `vol_window: 63`, the same three months as the signal's window. The sizing is the one change. One trial, the fourth in the family.
- Benchmark: `cash` (the bill rate), because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a volatility below the broad unit's 13.5% a year, about 10%. Turnover at or below the broad unit's 0.045. A mean return above bills after costs, with a Sharpe ratio between 0 and 0.3.
- **Refuted:** a mean excess return over bills at or below 0 after costs, or a mean excess after the source's sample end, July 2011, that isn't above 0 (the harness's `after the source` check). If the volatility doesn't fall below the broad unit's, the mechanism for the revision is refuted too, whatever the return.

## The test

`uv run python scripts/backtest.py commodity-futures-same-season-inverse-vol`, on Yahoo Finance's daily continuous front-month series for the sixteen contracts. The five-year lag needs 1,197 bars before the first score, so the record runs from 2005-02-02 to 2026-12-04 (5,502 days). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half a spread estimated from each bar's range (#1175), and shorts pay the default borrow fee. The tax rules don't cover shorts, so the result is before tax. The benchmark is cash. One trial, the fourth in the family, so the earlier three members were run again with `--family`, to count four trials.

## The result

**Rejected.** The record is `backtests/commodity-futures-same-season-inverse-vol.json`.

| | This unit, net | `commodity-futures-same-season-broad`, net | Bills |
|---|---|---|---|
| Return a year | −0.8% | +0.8% | +1.8% |
| Sharpe ratio | −0.29 | −0.01 | — |
| Volatility a year | 7.9% | 13.5% | — |
| Max drawdown | −27.6% | −40.0% | — |
| Turnover (the record's `turnover`) | 0.037 | 0.045 | — |
| Costs' share of the Sharpe ratio before costs | 107% | 84% | — |

- The deflated Sharpe ratio is 0.012 over 4 trials, against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over bills is −0.009% a day.
- **The book did what the revision said.** Its volatility fell from 13.5% to 7.9% a year, below the 10% that the thesis expected, and its drawdown fell from 40% to 28%. Turnover fell from 0.045 to 0.037. So the mechanism for the revision held: equal risk across the whole cross-section is a much quieter book.
- **But the quieter book showed no edge.** Costs took 107% of the Sharpe ratio before costs, so before costs the book earned about what bills did, and after costs less. The broad unit's equal shares in the extremes earned more before costs. Two reasons from the thesis may explain it: the contracts with scores near the mean, which this book also holds, add costs and little signal, and the quiet contracts that the weights favour may carry less of the seasonal return. This test did not separate the two.
- **After the source.** The harness split the backtest at the source's sample end, 2011-07-31. Before it (1,641 days), the book had a Sharpe ratio of +0.19 and a mean excess over bills of −0.002% a day. After it (3,861 days), a Sharpe ratio of −0.18 and a mean excess of −0.012% a day. So the edge was weak even in the source's own period, and below zero after it.
- **The thesis did not hold.** The mean excess after costs is not above 0, and the mean excess after the source's sample end is below 0.

Across the four members, the family's result does not change: the seasonal signal in Yahoo's commodity front months earned a little up to 2011 and nothing after. A slower signal, a wider cross-section and equal risk each made the book cheaper or quieter, and none of them made it earn more than bills. The family's open question is now the data, not the rule: whether the edge in the source is in the contracts, or in roll gaps that a continuous series with an unstated roll can't separate from it.

## What it had to do without

- **A stated roll.** Yahoo's continuous series rolls on its own day and is unadjusted (#464). The harness's `futures roll` check warns for all sixteen. A roll gap that falls in the same months each year can look like a seasonal return, in the signal and in the result. The inverse-volatility weights read the same series, so a roll gap also adds to a contract's measured volatility.
- **The source's cross-section.** Sixteen contracts, against the source's 24.
- **The source's rule.** The source ranks on one calendar month over all past years, and holds the extremes. This unit keeps the family's three-month window over five years, and holds the whole cross-section, so that it changes one thing at a time from the broad unit.
- **Bars as a calendar.** The lag of 252·k − 63 bars stands for "the same three months k years ago". Holidays and the count of trading days in a year move it by a few days over five years.

## Datasets that would make it better

`wanted` in the YAML lists Norgate Futures: back-adjusted continuous contracts with a stated roll and the deferred months, so that the signal and the volatility read returns with no roll gap. After four trials on Yahoo's front months, that is the change that this family needs next.

## Literature issues

No new source. The sources are open already:

- #1651: Keloharju, Linnainmaa and Nyberg (2016), *Return seasonalities*.
- #1652: Heston and Sadka (2008), *Seasonality in the cross-section of stock returns*.
