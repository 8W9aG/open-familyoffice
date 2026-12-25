# Commodity futures: the same season in past years, less the contract's own mean

Draw `draw-1217164033`: a revise draw for a monthly strategy in the futures market, on `commodity-futures-same-month`. That unit's family has four members, and all four were rejected. This is the fifth trial in the family. This thesis was written before any test.

## In brief

- **Claim:** Ranking commodity futures on a season of past years less each contract's own five-year mean shows the seasonal edge that the raw sum hid.
- **Rule:** Each month, hold long the four of sixteen commodity futures whose next three months beat their own five-year mean most in past years, and short the four that fell furthest below it.
- **Result:** Return −7.7% a year against bills' +1.8% from 2005 to 2026, Sharpe −0.73, with a drawdown of 88%; rejected.

## What failed in the earlier units

- `commodity-futures-same-month` ranked eight CME commodity futures each month by the sum of their returns in the same calendar month over the past five years. It held the two highest long and the two lowest short. Rejected. Costs took 260% of its Sharpe ratio before costs.
- `commodity-futures-same-season` used the next three months in place of one, so that the ranking changed more slowly. Rejected: costs took 97% of the Sharpe ratio before costs.
- `commodity-futures-same-season-broad` ranked sixteen contracts on the same three-month signal, and held the four highest long and the four lowest short in equal shares. Rejected, but the best of the four: +0.8% a year, Sharpe −0.01, with a Sharpe ratio of +0.70 before the source's sample end (July 2011) and −0.10 after it.
- `commodity-futures-same-season-inverse-vol` held all sixteen at equal risk. Its volatility fell to 7.9% a year, but it earned about what bills did before costs. Rejected.

Each of the four changed how often the book trades, how wide it is, or how it holds the signal. None of them changed what the signal measures. All four score a contract by the sum of its returns in one season over five years. That sum has two parts: the contract's seasonal return, which the thesis is about, and the contract's mean return over the five years, which is not seasonal at all. A contract that fell 60% over five years, such as natural gas in contango or platinum after 2008, has a low sum in every season. So the earlier books were in part a five-year return sort: they held long the contracts that rose most over five years and short the ones that fell most, in each month. That is a bet on five-year momentum, and in commodities the long-horizon return tends to reverse, not to go on. The signal's seasonal part may have been there, and the drift part could hide it.

## The claim

A commodity future's return in a season of past years, less its own mean return over the same years, ranks its return in that season this year. So a book long the contracts whose next three months were best compared with their own average over the past five years, and short the ones whose next three months were worst compared with their own average, earns more than bills after costs.

## The mechanism

The mechanism is the family's: commodities have calendars that do not move from year to year (planting and harvest, the driving season, the heating season, the feedlot cycle). Hedgers trade on that calendar and pay the speculators who take the other side, so a contract's expected return depends on the season, and it repeats each year. The traders who lose to the rule are the seasonal hedgers, who pay for insurance that they need, and the speculators who trade without reference to the season.

The revision adds one point. The seasonal premium is a deviation from a contract's normal return, not the normal return itself. Keloharju, Linnainmaa and Nyberg's title, *Return seasonalities*, and Heston and Sadka's signal both describe a return in a calendar month that differs from the asset's return in other months. When one contract's mean is far below the others' for five years, a raw sum ranks it last in every season, and the book shorts it all year: that position carries no seasonal information. Taking the contract's own mean out of its score leaves only the part of the score that changes with the season.

There are reasons to expect little. The four earlier trials found no edge after 2011. Yahoo's continuous series rolls on an unstated rule (#464), and a roll gap in the same months each year is a seasonal return in this signal too: subtracting the mean does not remove it. And the drift may have been a part of what earned the small positive return before 2011.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". The main source, as for the earlier units. The family's later members give its sample end as 2011-07-31 and its publication as 2014, and this unit keeps those dates. The paper's own text, and so its exact commodity signal, was not read for this family (the journal's page refused the fetch). This unit's rule is its own.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks. Not read; open as #1652.

No literature page in `docs/literature/` covers seasonality. This run is unattended, so no source outside the repo was read.

## What the dependency graph says

The reports in `docs/tickers/` for `CL`, `HO`, `PL`, `ZC` and `SB` each say that the latest build has no usable edge for the contract. The other eleven contracts have no report. So the thesis uses no edge, and no edge disagrees with it. The reports' month-of-the-year tables read the full history to their `data_through`. This rule does not use them: it reads only each contract's own past five years at each bar.

## The exact rule

- Tickers: the sixteen of `commodity-futures-same-season-broad`: `CL`, `NG`, `HO`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `LE`, `HE`, `KC`, `SB`, `CT`, `CC`, Yahoo Finance's continuous front-month series, on weekday bars.
- Daily return: `r = return(price(weekdays), day)` with `day: 1`.
- Seasonal part: for each year k from 1 to 5, the sum of the daily returns over the 63 bars that started 252·k bars ago, `lag(sum(r, season), 252·k − 63)`, with `season: 63`. The five are added up, as in the earlier units, but from sums of daily returns in place of 63-bar returns, so that both parts below are in the same units.
- Mean part: the sum of the daily returns over the past 1,260 bars, `sum(r, years)` with `years: 1260`, over 4. With 252 bars a year, that is the mean sum of daily returns in a 63-bar season over the five years, times five: the value that the seasonal part would have if the contract had no seasonality. The five seasons lie inside the 1,260 bars.
- Score: the seasonal part less the mean part. The grammar has no sum of two nodes or product, so a + b is written `difference(a, difference(0, b))`, and the mean part is `ratio(sum(r, years), value(quarters))` with `quarters: 4`.
- Sizing: `long_short`, top 4, equal weights, as in the broad unit, so that this unit changes only the signal. The book holds 12.5% long in each of the four highest scores and 12.5% short in each of the four lowest. Gross exposure 1.
- Rebalance: monthly, at the start of the month (the harness's monthly horizon).
- Parameters: `day: 1`, `season: 63`, `lag1: 189`, `lag2: 441`, `lag3: 693`, `lag4: 945`, `lag5: 1197`, `years: 1260`, `quarters: 4`, `holdings: 4`, `zero: 0`. These are the calendar's values and the broad unit's, not tuned. One trial, the fifth in the family.
- Benchmark: `cash` (the bill rate), because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a mean return a little above bills after costs, with a Sharpe ratio between 0 and 0.3, and a smaller gap between the Sharpe ratio before July 2011 and the one after it than the broad unit's (+0.70 against −0.10). Turnover near the broad unit's: the mean part changes slowly, so it should add little.
- **Refuted:** a mean excess return over bills at or below 0 after costs, or a mean excess after the source's sample end, 2011-07-31, that isn't above 0 (the harness's `after the source` check). If the result is close to the broad unit's, the drift was not what hid the seasonal part, and the mechanism of the revision is refuted too.

## The test

`uv run python scripts/backtest.py commodity-futures-same-season-net-of-mean`, on Yahoo Finance's daily continuous front-month series for the sixteen contracts. The five-year sums need 1,260 bars before the first score, so the record runs from 2005-02-02 to 2026-12-16 (5,510 days). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay half a spread estimated from each bar's range (#1175), and shorts pay the default borrow fee. The tax rules don't cover shorts, so the result is before tax. The benchmark is cash. One trial in the family. While this test ran, another draw (`draw-1217164603`, #3417) landed `commodity-futures-same-season-own-mean`, a twin of this unit (see below). So this unit is the sixth trial in the family, not the fifth, and the five other members were run again with `--family`, to count six trials. None of their verdicts changed. Their summaries now give the numbers of the new run, which moved by at most 0.1 point.

## The result

**Rejected.** The record is `backtests/commodity-futures-same-season-net-of-mean.json`. The broad unit's numbers are from its record in the same family run.

| | This unit, net | `commodity-futures-same-season-broad`, net | Bills |
|---|---|---|---|
| Return a year | −7.2% | −9.4% | +1.8% |
| Sharpe ratio | −0.69 | −0.86 | — |
| Volatility a year | 12.8% | 13.0% | — |
| Max drawdown | −87.6% | −92.3% | — |
| Turnover (the record's `turnover`) | 0.048 | 0.045 | — |
| Costs, as a share of the starting capital | 1.79 | 1.55 | — |
| Costs' share of the Sharpe ratio before costs | 316% | 1,581% | — |
| Sharpe ratio before 2011-07-31 (1,641 days) | +0.41 | +0.49 | — |
| Sharpe ratio after it (3,869 days) | −0.94 | −1.20 | — |

- The deflated Sharpe ratio is 0.000 over 6 trials, against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over bills is −0.034% a day.
- **Before costs, the revision helped.** From the trading-speed check, the Sharpe ratio before costs was about +0.3, against about +0.06 for the broad unit. So taking each contract's own mean out of its score left a ranking that earned more before costs than the raw sum did. That agrees with the mechanism of the revision: the drift in the raw sum was noise, not signal.
- **After costs, it lost.** Costs came to about 1.8 times the starting capital over 22 years, and took about three times the Sharpe ratio before costs. The mean part changes slowly, as the thesis expected, but turnover still rose a little, from 0.045 to 0.048. The cost is the harness's estimate from each bar's range, which for a future is mostly its volatility, not its one-tick spread, so the real cost may be lower. But an edge of about +0.3 before costs, in a book whose legs change most months, would not pay a realistic cost by much.
- **After the source.** The harness split the backtest at the source's sample end, 2011-07-31. Before it, the book had a Sharpe ratio of +0.41 and a mean excess over bills of +0.011% a day. After it, a Sharpe ratio of −0.94 and a mean excess of −0.053% a day. The gap between the two periods (1.35) is a little smaller than the broad unit's (1.69), as the thesis expected, but the edge after the source is still well below zero.
- **The thesis did not hold.** The mean excess after costs is below 0, and so is the mean excess after the source's sample end. The revision's own mechanism held in part: the signal less the mean was better before costs than the raw sum. It was not enough.

## A twin trial

`commodity-futures-same-season-own-mean` (#3417) was drawn about 5 minutes after this unit's draw, and it tests the same idea: the family's seasonal score less each contract's own five-year mean, on the same sixteen contracts and the same sizing. This unit's thesis and test were done before that unit landed on `main`, and without reading it. The rules differ in how they measure a return. That unit takes the mean of the five 63-bar returns, less the mean of the rolling 63-bar return over the same five years. This unit adds sums of daily returns. The two results are close:

| | This unit | `commodity-futures-same-season-own-mean` |
|---|---|---|
| Return a year | −7.2% | −7.1% |
| Sharpe ratio | −0.69 | −0.69 |
| Max drawdown | −87.6% | −85.7% |
| Costs' share of the Sharpe ratio before costs | 316% | 308% |

Their daily returns have a correlation of 0.77. So the result does not depend on how the return is measured. Both are trials in the ledger, and the family's DSR counts both. A second trial of one idea is a cost: it raises the bar for every later member of the family.

Across six members, the family's result does not change: the seasonal signal in Yahoo's commodity front months earned a little up to 2011 and lost after it. A slower signal, a wider cross-section, equal risk and now a signal net of drift each changed the book as their theses said, and none made it earn more than bills after costs. The family's open question is still the data: whether the edge before costs is in the contracts or in roll gaps that fall in the same months each year.

## What it had to do without

- **A stated roll.** The harness back-adjusts Yahoo's continuous series at each future's stated last trading day (#2836), but Yahoo's own roll day is not stated (#464). A roll gap that falls in the same months each year is a seasonal return in this signal too. Subtracting the contract's mean removes the average of its roll gaps over the year, but not the gap in the month that it falls in.
- **Sums of daily returns.** The grammar has no log, so the score adds simple daily returns. For a contract that moves 50% a year, a sum of daily returns differs from the compounded return. The seasonal part and the mean part are both sums of the same daily returns, so the two parts are in the same units, and the difference cancels in the score.
- **The source's rule.** The source ranks on one calendar month over all past years. This unit keeps the family's three-month window over five years, so that it changes one thing at a time from the broad unit.
- **Bars as a calendar.** The lag of 252·k − 63 bars stands for "the same three months k years ago". Holidays and the count of trading days in a year move it by a few days over five years.

## Datasets that would make it better

`wanted` in the YAML lists Norgate Futures: back-adjusted continuous contracts with a stated roll and the deferred months, so that the seasonal part, the mean part and the result read returns with no roll gap. After six trials on Yahoo's front months, that is the change that this family needs next.

## Literature issues

No new source. The sources are open already:

- #1651: Keloharju, Linnainmaa and Nyberg (2016), *Return seasonalities*.
- #1652: Heston and Sadka (2008), *Seasonality in the cross-section of stock returns*.
