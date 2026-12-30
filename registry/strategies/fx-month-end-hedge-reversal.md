# The dollar's rebound after the month-end fix, against equity hedgers

Draw `draw-1217115024`: a revise draw for a daily strategy in the fx market, on `fx-month-end-equity-hedge`. This unit is a new trial in that unit's family (`family: fx-month-end-equity-hedge`). The parent's result stays published. This thesis was written before any test of this unit.

## In brief

- **Claim:** After the month-end fix, the dollar moves back against the equity hedgers' order on the next month's first weekday.
- **Rule:** On each month's first weekday, hold EURUSD, GBPUSD, AUDUSD and NZDUSD short when SPY beat EFA over 20 days, long when it lagged, else bills.
- **Result:** Sharpe -0.38 and +1.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 9%; rejected.

## What failed in the parent

`fx-month-end-equity-hedge` held EURUSD, GBPUSD, AUDUSD and NZDUSD over the month's last weekday, on the side of the equity hedgers' order at the London 4pm fix. It was rejected. Its write-up reports Sharpe -2.40, and a return before costs that was not positive. Its record, rerun since under the current harness and again with this unit's family, gives Sharpe -0.85 and +0.1% a year, against bills' +1.8%, still rejected. Its write-up gives two causes:

- **The move reverses inside the day held.** The source finds that 72% of the move in the hour before the fix is reversed by noon the next day. Yahoo's daily bar closes at 00:00 UTC, eight hours after the fix, so the parent's day held the move into the fix and much of its reversal.
- **Costs.** Each month end paid about 11 basis points to enter and 11 to leave before 2024, from the range estimate of the spread.

This revision addresses the first cause. It takes the other side of the hedgers' flow, on the day after the fix, so it holds the part of the reversal that comes after 00:00 UTC. It can't address the second cause: any one-day trade in these pairs each month pays the same costs under the harness's cost model.

## The claim

After the month-end fix, the dollar moves back against the equity hedgers' net order. So when US equities beat foreign equities over the month, the dollar rises against the euro, the pound, the Australian dollar and the New Zealand dollar on the first weekday of the next month. When US equities lag, the dollar falls. Hold the four pairs short on the first weekday of the month after US equities beat foreign equities, and long after they lag. Hold bills on all other days.

## The mechanism

The parent's write-up gives the hedging channel. Fund managers that hedge foreign equities adjust their hedges at the London 4pm fix on the month's last trading day. When US equities beat foreign equities over the month, their net order sells dollars at the fix, and the dollar falls into the fix.

The banks that fill those orders at the fix price take the other side. They hold the position after 16:00 London and unwind it as liquidity comes back. So the price that the hedgers' order pushed moves back. The source measures this: 72% of the move in the hour before the fix is reversed by noon the next day. Evans (2014) finds that the move into the fix reverses after it, in 21 pairs from 2004 to 2013.

Yahoo's daily close at 00:00 UTC cuts that reversal in two. The part from 16:00 London to 00:00 UTC is in the parent's day. The part from 00:00 UTC to noon London the next day is in the first weekday of the next month. This rule holds that second part. Liquidity providers earn it, and the hedgers lose it: they trade at a known time, in a known direction, and pay a price that the market gives back the next day.

There are reasons to expect only a small effect:

- The source's coefficient is 14 basis points of currency move into the fix for a 10% equity outperformance. A typical month's gap between US and foreign equities is a few percent. So the move into the fix is a few basis points, and the part of its reversal after 00:00 UTC is less.
- The rule holds a whole day of other news to capture that part.
- Under the harness's range estimate of the spread before 2024, costs are about 22 basis points a month.

## The sources

- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72. <https://doi.org/10.1016/j.finmar.2014.11.001>. The main source, as the parent's write-up gives it. Its intraday data run from 28 April 2004 to 31 December 2012 (the sample end). The journal published it in volume 22, 2015. It regresses the currency return from 15:00 to 16:00 London on the last day of the month on the equity return "from the first to the second last day of the month". It finds that "72% of the price movement in the hour leading up to the fix has been reversed before noon of the next day".
- Evans, M. D. D. (2014). Forex trading and the WMR fix. Second draft, November 2014. Rates move about ±15 basis points between 15:45 and 16:00 on month-end days, and these moves reverse after the fix, in 21 pairs from 2004 to 2013.

No web search was made for this unit (an unattended run). Neither source has a page in `docs/literature/`. Issues #1857 and #1858 already ask for their reviews.

## What the dependency graph says

The rule rests on no graph edge. The signal is an equity return gap read at one day of the month, and the graph's edges are lags between whole series. So the thesis uses none of the graph's edges.

## The exact rule

- Tickers: `EURUSD`, `GBPUSD`, `AUDUSD` and `NZDUSD`, Yahoo Finance daily closes, as in the parent. Each is quoted in dollars, so a weaker dollar is a rise in each.
- The signal: `return(EFA, 20) − return(SPY, 20)`, the MSCI EAFE fund's return over its last 20 closes less the S&P 500 fund's, both from Yahoo Finance. This is the parent's signal with its sign reversed. When SPY beat EFA, the hedgers sold dollars at the fix, so the reversal buys dollars: the score is below 0, and the rule holds the four pairs short. When SPY lagged EFA, the rule holds them long.
- The window: `month_end(weekdays) == 2` (as `ge` and `le` on 2). The parent's gate on 3 held the last weekday (its write-up, *The exact rule*). So the gate on 2 holds the next weekday's bar: the first weekday of the next month, from 00:00 UTC to 00:00 UTC on the day after it. The equity returns end at the close of the second last weekday, as the source's do.
- Sizing: `side: sign`, equal weights, a quarter of the book in each pair. Bills (DTB3) on all other days.
- Parameters: `window: 20`, `days: 2`, `zero: 0`. The window and the pairs are the parent's, and were not tuned. One trial, the family's second.
- Benchmark: `cash`.

## The result expected, and what refutes it

- **Expected:** a small positive mean return before costs on the days held, and most probably a Sharpe ratio below bills' after costs, because the costs before 2024 are larger than the part of the reversal left after 00:00 UTC. It most probably doesn't clear the deflated Sharpe ratio.
- **Refuted:** a mean return before costs on the days held at or below 0 (the harness's `trading speed` check), or a mean excess after the source's sample end (2012-12-31) that isn't above 0 (the `after the source` check). A positive return before costs that costs remove supports the mechanism but rejects the unit.

## The test

`uv run python scripts/backtest.py fx-month-end-hedge-reversal`, on Yahoo Finance daily closes for the four pairs and for SPY and EFA, from 2003-12-03 to 2026-12-16 (5,996 bars). Idle cash earns FRED's three-month bill rate (`DTB3`). A held pair earns or pays its carry. Fills pay half a spread: the quoted spread from 2024-01-01, and before that an estimate from each bar's range. The benchmark is cash. The family now has two trials, so the parent was rerun with `--family`.

The record's trades confirm the timing: the rule holds the bar of each month's first weekday (such as 2004-02-02 and 2004-03-01). When a holiday is missing from the bars, it holds two bars.

## The result

**Rejected.** The record is `backtests/fx-month-end-hedge-reversal.json`.

| | Strategy, net | Bills |
|---|---|---|
| Return a year | +1.0% | +1.8% |
| Sharpe ratio | -0.37 | |
| Max drawdown | -8.6% | |

- The rule was in the market on 4.7% of bars (281 bars), about one day a month, as planned. Its deflated Sharpe ratio is 0.004 over 2 trials, against the level 0.95. StepM doesn't reject a zero alpha. Its mean excess over bills is negative.
- **After the source.** The mean excess over bills is negative both to the source's sample end (2012-12-31) and after it, so the `after the source` check fails.
- **The reversal is there before costs, but small and not significant.** The harness's `trading speed` check says that costs take 53% of the Sharpe ratio before costs, so the return before costs is positive. A separate check on the same closes, outside the harness, finds the same. On the 276 first weekdays from 2004 to December 2026, the mean signed return of the four pairs is +4.2 basis points (t = 1.15). It is +6.8 basis points (t = 0.94) to the end of 2012, and +2.5 basis points (t = 0.66) after it. The slope of the pairs' return on the signal is +0.021, the sign that the thesis expects. The parent's last weekday had a slope of -0.017 and a mean of -1.1 basis points (t = -0.38). So the two units agree on one reading: the daily bars move back against the hedgers' order, on the fix day and on the day after it. But neither move is distinguishable from 0.
- **The thesis held only in part.** Its sign held before costs, on both sides of the source's sample end, as the thesis expected. It doesn't refute the mechanism. But the move is a few basis points a month, smaller than the costs, and not significant, so the unit is rejected, as expected.
- **Costs.** Costs took 27.6% of the book over the test, about 1.2% a year, which is about 10 basis points a month. That is more than twice the move before costs.

## What the unit had to do without

- **The fix hour and the morning after it.** The source measures the reversal from 16:00 London to noon the next day. Yahoo's daily bars cut it at 00:00 UTC, so this rule holds only the part after midnight, and also the afternoon and evening of the next day, which add noise.
- **Each country's own equity index,** as in the parent. The rule has one dollar signal, SPY against EFA in dollars, so it can't trade a pair on its own country's equities, nor the three pairs quoted in other currencies.
- **Quoted spreads before 2010-09.** The range estimate of the spread is larger than a dealer's quoted spread. The unit is still rejected with quoted spreads from 2010-09-01 (#1358, below).

## Wanted

The spec's `wanted` lists hourly FX bars from the fix to noon the next day, and quoted spreads of the four pairs before 2024 (#1358).

## Literature

- Issue #1857: Melvin and Prins (2015), already open.
- Issue #1858: Evans (2014), already open.

No new source was read, so no new literature issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.04% | +0.94% |
| Sharpe ratio, net | -0.366 | -0.418 |
| Maximum drawdown | -8.6% | -8.6% |
| Costs, of capital | 27.6% | 30.0% |
| Deflated Sharpe ratio | 0.004 | 0.002 |

The verdict does not change.

## Rerun with the right days (2026-12-29, #4811)

Yahoo's daily currency bars have no Friday since August 2010. The bar dated Sunday holds Friday's session (#933), but `month_end(weekdays)` counted it as no weekday of its own. So from October 2010, this rule held nothing for the months that end on a Monday. For those that end on a Tuesday, it held the last weekday, the day of the fix, as well as the first weekday of the next month. Now the bar counts as its Friday. From October 2010 to December 2026, the rule holds the month's first weekday once in 193 of 195 months, against 166 before. The other two are January 2025 and January 2026. Yahoo has no bar for 31 December there, so the rule holds 2 January. Its spec didn't change, and both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Bars held | 281 | 279 |
| Return a year, net | +0.94% | +0.99% |
| Sharpe ratio, net | -0.418 | -0.381 |
| Maximum drawdown | -8.6% | -8.6% |
| Costs, of capital | 30.0% | 30.7% |
| Mean a bar held, over bills, net | -7.0 bp | -6.6 bp |
| Deflated Sharpe ratio, over 3 trials | 0.000 | 0.000 |

The verdict does not change. The result is a little better on the right days, and still below bills.
