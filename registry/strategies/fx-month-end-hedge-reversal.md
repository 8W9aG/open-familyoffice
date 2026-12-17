# The dollar's rebound after the month-end fix, against equity hedgers

Draw `draw-1217115024`: a revise draw for a daily strategy in the fx market, on `fx-month-end-equity-hedge`. This unit is a new trial in that unit's family (`family: fx-month-end-equity-hedge`). The parent's result stays published. This thesis was written before any test of this unit.

## What failed in the parent

`fx-month-end-equity-hedge` held EURUSD, GBPUSD, AUDUSD and NZDUSD over the month's last weekday, on the side of the equity hedgers' order at the London 4pm fix. It was rejected: Sharpe -2.40, and its return before costs was not positive. Its write-up gives two causes:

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
