# Commodity futures: the same three-month season in past years, across sixteen contracts

Draw `draw-1204151410`: a revise draw for a monthly strategy in the futures market, of `commodity-futures-same-month`. This unit is the third trial in that unit's family (`family: commodity-futures-same-month`). The earlier units' results stay published. This thesis was written before any test.

## In brief

- **Claim:** The commodity seasonal edge shows more clearly in a cross-section of sixteen futures than of eight.
- **Rule:** Each month, hold long the four of sixteen commodity futures with the highest five-year return over the next three months, and short the four lowest.
- **Result:** Return +0.7% a year against bills' +1.8% from 2005 to 2026, Sharpe −0.01, with a drawdown of 40%; rejected.

## What failed in the earlier units

- `commodity-futures-same-month` ranked eight CME commodity futures each month by the sum of their returns in the same calendar month over the past five years, and held the two highest long and the two lowest short. It was rejected: −5.6% a year against bills' +1.8%, Sharpe −0.42. Costs took 260% of its Sharpe ratio before costs. The ranking of one month had little to do with the ranking of the next, so the book replaced most of its legs each month.
- `commodity-futures-same-season` measured the next three months in place of one, so that the ranking changed more slowly. Turnover fell by a third, and costs took 97% of the Sharpe ratio before costs, in place of 260%. It was rejected too: −0.7% a year, Sharpe −0.09. Its Sharpe ratio was +0.52 before the end of 2014 and −0.31 after it.

So the signal was cheaper to trade in the second unit, but the edge before costs was still small, and it changed sign after 2014. Two long and two short of eight contracts is a narrow book: one contract's own news, such as a frost in one crop or a supply shock in one metal, decides much of each month's result. The book's volatility was 15% a year in both units, which is about the volatility of one commodity, not of a spread between groups.

## The claim

The seasonal edge in commodity futures is a property of the cross-section, so it shows more clearly in a wider one. So add eight contracts to the eight before, from the sectors that the earlier book held least: natural gas and heating oil (energy), platinum (metals), lean hogs (livestock), and coffee, sugar, cotton and cocoa (softs). Rank all sixteen each month by the earlier unit's three-month seasonal signal, and hold the four highest long and the four lowest short, in equal shares. That is the same top and bottom quarter of the cross-section as before. This long-short book has a lower volatility than the earlier units, and it earns more than bills after costs.

## The mechanism

The mechanism is the earlier units'. Commodities have calendars that do not move from year to year. The new contracts add more of them: the winter heating season for natural gas and heating oil, the hog cycle and the summer grilling demand for pork, and the harvests of coffee, sugar, cotton and cocoa, each in its own months and hemispheres. Hedgers trade on that calendar and pay the speculators who take the other side a premium at the times that they trade. The traders who lose to the rule are the seasonal hedgers, who pay for an insurance that they need.

With sixteen contracts, each leg holds 12.5% in place of 25%. A shock to one contract moves the book half as much, so a small edge that is common to the seasonal contracts has a better chance to show above the noise.

There are reasons to expect less:

- The second unit's edge before 2014 and its loss after it fit an edge that was traded away after publication. More contracts can't bring back an edge that the market now prices.
- Natural gas and heating oil have the strongest calendars, but those are also the most known. Their futures curves price the winter, so the front month's return in a season may not repeat.
- Yahoo's continuous series rolls on an unstated day and is unadjusted (#464). For a contract that rolls in the same months each year, the roll gap repeats each year too, and it can look like a seasonal return. The softs and the hogs roll in fixed months, so the new contracts add more of this risk.
- Turnover is not lower: the rule is the same, so the share of the book that changes each month should be about the same. Costs stay a large part of any edge.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. <https://www.nber.org/papers/w20815>. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". This is the main source, as for the earlier units. The NBER page gives the issue date as "December 2014". This time the working paper's PDF was read (§5.4.3 and Table 8, Panel C). Its words: "Our commodity-return data consist of 24 commodity futures assembled from a variety of sources and markets and cover the period January 1970 through July 2011." So the sample end is 2011-07-31, and the harness splits the backtest there, not at the end of 2014 as for the earlier units. (Table 8's note says the strategy's "sample period ends in January 2011". The text's date of the data is the one used.) The source's rule: each month, rank the commodities that have at least five years of history by their average return in the same calendar month over all past years. Hold the high group long and the low group short: two contracts in each until December 1993, then three, "as the number of commodities with sufficient historical return data increases to 15". The long-short book earned 0.93% a month (t = 1.93). A sort on the other calendar months earned −0.22% a month (t = −0.58).
- So the source's own commodity edge was only marginally significant, in a cross-section of 15 to 24 contracts. This unit's sixteen contracts are close to that width, and its four in each leg are a quarter of them, against the source's three of 15 or more. The three-month window and the five years are the family's, not the source's.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks.
- The earlier units' records, `backtests/commodity-futures-same-month.json` and `backtests/commodity-futures-same-season.json`.

## The exact rule

- Tickers: `CL`, `NG`, `HO` (energy), `GC`, `SI`, `HG`, `PL` (metals), `ZC`, `ZW`, `ZS` (grains), `LE`, `HE` (livestock), and `KC`, `SB`, `CT`, `CC` (softs). Yahoo Finance's continuous front-month series, on weekday bars. `NG`, `HO`, `PL`, `HE`, `KC`, `SB`, `CT` and `CC` are new tickers, registered in this PR. Yahoo's history of each starts in 2000, as for the eight before.
- Signal: the second unit's. For each year k from 1 to 5, the return over 63 bars that started 252·k bars ago: `lag(return(price, 63), 252·k − 63)`, the return over the three months that start at this month, k years ago. The score is the sum of the five returns, written with `difference`: a + b is `difference(a, difference(0, b))`.
- Sizing: `long_short`, top 4, equal weights. 12.5% long in each of the four highest scores and 12.5% short in each of the four lowest. Gross exposure 1.
- Rebalance: monthly, at the start of the month.
- Parameters: `season: 63`, `lag1: 189`, `lag2: 441`, `lag3: 693`, `lag4: 945`, `lag5: 1197`, `holdings: 4`, `zero: 0`. The sixteen contracts, and four holdings in place of two to keep the same quarters, are the one change. The rest are the second unit's values. One trial, the third in the family.
- Benchmark: `cash` (the bill rate), because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a volatility well below the earlier units' 15% a year, about 10% or less. A mean return above bills after costs, with a Sharpe ratio between 0 and 0.3.
- **Refuted:** a mean excess return over bills at or below 0 after costs, or a mean excess after the source's sample end, July 2011, that isn't above 0 (the harness's `after the source` check). If the volatility doesn't fall below the earlier units', the mechanism for the revision is refuted too, whatever the return.

## The test

`uv run python scripts/backtest.py commodity-futures-same-season-broad --family`, on Yahoo Finance's daily continuous front-month series for the sixteen contracts. The record runs from 2005-02-02 to 2026-12-04 (5,502 days). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half a spread estimated from each bar's range (#1175), and shorts pay the default borrow fee. The tax rules don't cover shorts, so the result is before tax. The benchmark is cash. It is the third trial in the family, so `--family` ran all three members again, and each record now counts three trials. The earlier units' verdicts did not change: `commodity-futures-same-month` is rejected at −5.6% a year, Sharpe −0.43, and `commodity-futures-same-season` at −0.8% a year, Sharpe −0.10. Each figure moved by a day of new data at most.

## The result

**Rejected.** The record is `backtests/commodity-futures-same-season-broad.json`.

| | This unit, net | `commodity-futures-same-season`, net | `commodity-futures-same-month`, net | Bills |
|---|---|---|---|---|
| Return a year | +0.7% | −0.8% | −5.6% | +1.8% |
| Sharpe ratio | −0.01 | −0.10 | −0.43 | — |
| Volatility a year | 13.5% | 15.0% | 15.0% | — |
| Max drawdown | −40.4% | −62.6% | −78.3% | — |
| Turnover (the record's `turnover`) | 0.045 | 0.047 | 0.071 | — |
| Costs' share of the Sharpe ratio before costs | 85% | 97% | 260% | — |

- The deflated Sharpe ratio is 0.175 over 3 trials, against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over bills is −0.0007% a day: zero, to the precision of the test.
- **The wider book was better, but not enough.** It is the best of the three members on each line of the table: it lost less, its drawdown was about half of the first unit's, and costs took a smaller share of its edge. But its return is still below bills after costs.
- **The volatility did not fall as expected.** It is 13.5% a year against 15.0%, not 10% or less. So the sixteen contracts did not diversify each other as much as the thesis said. Commodities that share a sector, such as crude oil and heating oil, or gold, silver and platinum, move together. And a season can move a whole sector together, so the four contracts in a leg can come from one sector. This test did not count how often they did. So the mechanism for the revision is refuted too.
- **After the source.** The harness split the backtest at the source's sample end, 2011-07-31. Before it (1,641 days), the book had a Sharpe ratio of +0.70 and a mean excess over bills of +0.027% a day. After it (3,861 days), it had a Sharpe ratio of −0.10 and a mean excess of −0.012% a day. So, as in the second unit, the edge was there in the source's own period, and it did not hold after it.
- **The thesis did not hold.** The mean excess after costs is not above 0, the mean excess after the source's sample end is below 0, and the volatility did not fall to 10%.

Across the family, the result is now clear: the seasonal signal in commodity futures earned money up to about 2011–2014, in the years that the source studied, and nothing after. A wider cross-section and a slower signal each cut the loss, but neither brought the edge back. A fourth trial in this family would need a different kind of change, such as a source of prices with a stated roll, not one more change to the rule.

## What it had to do without

- **A stated roll.** Yahoo's continuous series rolls on its own day and is unadjusted (#464). Most contracts roll in the same months each year, so a roll gap can look like a seasonal return, in the signal and in the result. The harness's `futures roll` check warns for all sixteen.
- **The source's cross-section.** Sixteen contracts, against the source's 24. Yahoo has more continuous commodity series, such as RBOB gasoline, palladium, soybean oil and meal, and Kansas City wheat, but each is close to a contract that the book already holds.
- **The source's rule.** The source ranks on one calendar month over all past years. This unit keeps the family's three-month window over five years, so that it changes one thing at a time.
- **Bars as a calendar.** The lag of 252·k − 63 bars stands for "the same three months k years ago". Holidays and the count of trading days in a year move it by a few days over five years.

## Datasets that would make it better

`wanted` in the YAML lists Norgate Futures: back-adjusted continuous contracts with a stated roll and the deferred months, so that the signal reads returns with no roll gap.

## Literature issues

No new source. The working paper was read for this unit, and its sources are open already:

- #1651: Keloharju, Linnainmaa and Nyberg (2016), *Return seasonalities*.
- #1652: Heston and Sadka (2008), *Seasonality in the cross-section of stock returns*.
