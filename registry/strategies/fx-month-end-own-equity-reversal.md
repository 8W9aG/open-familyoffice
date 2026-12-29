# Fade the month-end currency hedge, on each country's own equities, after a large gap only

Draw `draw-1229014452`: a revise draw for a daily strategy in the fx market, on `fx-month-end-equity-hedge`. This is the third trial in that unit's family. This thesis was written before any test of this rule.

## In brief

- **Claim:** After a country's equities beat or trail the US's by over 2%, its currency moves back once the month-end hedgers have traded.
- **Rule:** On each month's first weekday, hold each of four pairs long if its country's fund beat SPY by over 2% in 20 bars, short if it trailed by as much, else bills.
- **Result:** Sharpe -0.10 and +1.5% a year, against bills' +1.6% a year, from 2010 to 2026, with a drawdown of 2.5%; rejected.

## What failed before, and what this revision changes

`fx-month-end-equity-hedge` held EURUSD, GBPUSD, AUDUSD and NZDUSD on the month's last weekday, on the side of the equity hedgers' order at the London 4pm fix. `fx-month-end-hedge-reversal` took the other side on the next weekday. Both were rejected. Their write-ups name three causes:

- **The day held the move and its reversal.** The parent's daily bar closes eight hours after the fix. The second trial held the day after instead, and moved the mean from −1.1 to +4.2 basis points a month before costs (t = 1.15).
- **One signal for every pair.** Both units read SPY against EFA in dollars. EFA is mostly Japan and Europe, so it says little about Australia or New Zealand. Its dollar return also holds the currencies' own move.
- **Costs in every month.** Both trade each month end, also when the equity gap is near zero and there is little to hedge.

This revision keeps the four pairs, the monthly event and the second trial's day and side. It changes two things:

- **Each pair reads its own country's equities, in its own currency.** The source builds its signal from each country's index in local currency.
- **It trades a pair only after a gap of more than 2%.** The source's effect is proportional to the gap, and the cost isn't.

## The claim

When a country's equities beat or trail US equities by more than 2% in a month, its currency moves back on the next month's first weekday, against the hedgers' order at the month-end fix. So the currency rises after its equities beat the US's, and falls after they trail. That move pays more than the spread.

## The mechanism

Funds that hedge foreign equities adjust the hedge once a month, at the London 4pm fix on the last trading day. When a country's equities rise more than others, foreign holders have too small a hedge, and sell its currency at the fix. Dealers take the other side and move the price to do it. The order carries no news on the currency, so the price comes back when it stops. The hedgers lose to the rule: they pay for speed at a known time. The rule is a late and small provider of that liquidity.

The order grows with the gap between the two markets, so a large gap should give a larger push and a larger return.

## The sources

- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72. <https://doi.org/10.1016/j.finmar.2014.11.001>. This is the main source. `fx-month-end-equity-hedge` read its November 2013 draft, and the figures here are from that write-up. No source was read again for this unit. Its data end on 2012-12-31, and it was published in 2015. A 10% equity outperformance goes with 14 basis points of depreciation in the hour before the fix, and 72% of the hour's move is reversed before noon of the next day.

## What was known before the test

This thesis isn't blind to the data, so its after-source window isn't a clean one.

- The day and the side come from `fx-month-end-hedge-reversal`, which earned +4.2 basis points a month before costs with the SPY and EFA signal, +2.5 of them after 2012 (t = 0.66).
- `month-end-fix-equity-hedge-hour`, in another family, tested the hour before the fix itself, on EURUSD and GBPUSD. The pairs moved 2.7 basis points a month *against* the hedgers' side there. That speaks against the mechanism: with no push into the fix, there is nothing to reverse. Its write-up guesses that EFA is the fault. This unit replaces EFA.
- No result with each country's own fund, or with a least gap, was seen.

## What the dependency graph says

The latest reports on `EURUSD` and `AUDUSD` say that the graph has no usable edge into either pair (`docs/tickers/EURUSD.md` and `docs/tickers/AUDUSD.md`, section 4). `GBPUSD` and `NZDUSD` have no report. The rule rests on no edge.

## The exact rule

- **Tickers:** `EURUSD`, `GBPUSD`, `AUDUSD` and `NZDUSD`, Yahoo Finance daily closes, as in the parent.
- **Each pair's equity fund:** `EWG` (Germany) for the euro, `EWU` for the pound, `EWA` for the Australian dollar and `ENZL` for the New Zealand dollar. No fund of the whole euro area is registered, so Germany stands for it. `ENZL` lists in September 2010, so `NZDUSD` isn't traded before then.
- **The gap:** the fund's return for the month so far, in the pair's own currency (its price over the pair's), less `SPY`'s. Both use Yahoo's `Adj Close`, because these funds pay 1.4% to 3% at a time in June or December, and a raw close would show that as a fall. Dividends paid later scale both ends of the month alike, so they cancel.
- **The day:** `month_end(weekdays) == 2`. The rule then reads the closes to the month's second last weekday, fills at the close of the last weekday (00:00 UTC, after the fix), and holds the first weekday of the next month.
- **The side:** long the pair when its gap is above +2%, short when it is below −2%, and nothing between.
- **Size:** a quarter of the book in each pair traded, and bills in the rest.
- **Why 2%:** it is worked out from the source and the costs, not from a test. 14 basis points for each 10%, times 72% reversed, is 1.0 basis point for each 1% of gap. Entering and leaving costs the quoted spread of 1, 1, 2 and 3 basis points, a mean of 1.75, and a small commission. So the trade breaks even near a gap of 2%.
- **Parameters:** `month: 1`, `days: 2`, `big: 0.02`, `small: -0.02`, `share: 0.25`, `zero: 0`. One trial.
- **Benchmark:** `cash`.

## The result expected, and what refutes it

- **Expected:** a mean return before costs above the second trial's 4.2 basis points on each pair traded, and lower costs a year. After costs, a return near that of bills. The rule holds a pair on two or three days in a hundred, so it most probably doesn't clear the deflated Sharpe ratio over three trials. The most likely label is rejected.
- **Refuted:** a mean return before costs on the positions held at or below 0. A mean that isn't larger than the same rule's on gaps under 2% refutes the reason for the least gap.

## A correction to the spec after its first run

The first run of this unit was on 2026-12-29 at 01:47 UTC, with a spec that didn't do what the thesis says. It gave a Sharpe ratio of −0.04 and +1.6% a year, against bills' +1.6%, and it was rejected. A check of its positions, month by month, found the fault before anything else was changed. Yahoo's daily currency bars have carried the dates Sunday to Thursday since August 2010 (#933): there is no Friday bar, and the Sunday bar closes at the start of Monday. That broke the rule in two places:

- **The gap was 0 in most months that end on a Friday.** `period_first` starts the month at the *next* bar. After the last Thursday, that is often a Sunday in the new month. So the month's return was read from a single bar, and the rule held nothing in 61 of 83 such months.
- **`month_end(weekdays) == 2` picks the wrong bars.** It never holds for the 28 months that end on a Monday, because their second last weekday is a missing Friday. In months that end on a Tuesday, it holds for the Sunday bar and the Monday bar, so the rule also held the last weekday, which is the day of the fix.

The spec now has two changes:

- **The gap is over the last 20 bars,** the parent's window, not from the month's first bar. It is the change in the ratio of the fund, in the pair's currency, to `SPY`.
- **The day is found from two counts,** `month_end(all)` and `month_end(weekdays)`. The rule acts so that it fills at the last close before the next month's first weekday, and holds one bar. When that weekday is a Friday, the bar held is the Sunday bar, which runs over the Friday and the weekend.

The second run, at a Sharpe ratio of +0.08, still held two bars in the months that end on a Wednesday, from a mistake in the day's condition. It was also rejected. The condition was then checked on the calendar alone, without prices: it holds the right bar in each of the 194 months from October 2010 to November 2026. The third run is the one recorded.

The pairs, funds, side, day, 2% gap and size are as in the thesis, and no change was chosen for its result. But the first two runs still count as looks at the data. So this unit has used three trials and its family five, two more than the harness counts.

## The test

`uv run python scripts/backtest.py fx-month-end-own-equity-reversal`, on Yahoo Finance daily closes from 2010-10-05 to 2026-12-28 (4,229 periods). The test starts there, and not in 2003, because the rule's one score reads all four funds, and `ENZL` has no price before September 2010. The thesis expected only `NZDUSD` to wait for it. So the family's most costly years, before the quoted spreads start in September 2010, aren't in this test, and its figures can't be set beside the other two members' without that caution.

Idle cash earns FRED's three-month bill rate (`DTB3`). A held pair earns or pays its carry. Fills pay half the quoted spread and a commission. The benchmark is cash.

## The result

**Rejected.** The record is `backtests/fx-month-end-own-equity-reversal.json`. Its figures are net of costs and before UK tax.

| | Strategy, net | Bills |
|---|---|---|
| Total | +28.0% | +29.9% |
| Return a year | +1.5% | +1.6% |
| Volatility | 0.9% | 0.1% |
| Sharpe ratio | -0.10 | |
| Max drawdown | -2.5% | 0.0% |

- **The checks.** The deflated Sharpe ratio is 0.198 over the 3 trials that the harness counts, against the level 0.95. With the two runs above it would be lower. StepM doesn't reject a zero alpha. The rule held a pair on 176 bars, 4.2% of them, at a mean gross exposure of 2.3%.
- **After the source.** The mean excess over bills is a little below 0 after 2012-12-31, so the `after the source` check fails.

A separate check on the same closes, outside the harness, gives the move before costs. It finds the same holdings: 173 months, at a mean gross exposure of 2.3%. A month's mean is over the pairs held in it.

| Positions, October 2010 to November 2026 | Months | Mean a month | t |
|---|---|---|---|
| Gap over 2% (the rule) | 173 | +5.2 bp | 1.35 |
| Gap of 2% or less (not traded) | 170 | +3.9 bp | 1.22 |
| Gap over 2%, to 2012 | 23 | +1.5 bp | 0.14 |
| Gap over 2%, after 2012 | 150 | +5.8 bp | 1.39 |
| `EURUSD`, gap over 2% | 104 | +6.3 bp | 1.31 |
| `GBPUSD`, gap over 2% | 93 | +5.4 bp | 0.89 |
| `AUDUSD`, gap over 2% | 93 | -0.4 bp | -0.06 |
| `NZDUSD`, gap over 2% | 104 | +1.9 bp | 0.28 |

- **The thesis isn't refuted by its own tests, but it isn't supported.** The mean before costs is above 0, and larger after large gaps than after small ones. Neither the mean nor the difference, 1.3 basis points, can be told from 0. The source implies a return that grows with the gap, and this shows no clear sign of it.
- **Most of the gain is from 2016 to 2020:** +15.3 basis points a month (t = 2.25), against -0.3 before and +1.8 after. That is one good stretch of three, picked out after the test.
- **Costs took what there was.** They came to 3.4% of capital, about 3.5 basis points for each position opened and closed, against the 2 that the thesis assumed. A position earned about 3.4 before costs. So the true break-even gap is nearer 3.5% than 2%. A higher least gap would be a new trial, chosen after this result.
- **Each country's own fund didn't help the pairs that needed it most.** The parent's EFA signal says little about Australia and New Zealand, yet those two pairs earned almost nothing here.

With `month-end-fix-equity-hedge-hour`, which found no push into the fix on the hedgers' side, three tests of this channel have now failed to find it on these data with fund prices as the signal. The next revision in this family should not be another choice of signal or gap on daily bars.

## What the unit had to do without

- **The fix itself.** The daily bar starts eight hours after it, so part of the reversal is over before the rule holds a pair.
- **A Friday close.** The pairs' daily bars have none since August 2010. When the first weekday is a Friday, the rule holds the weekend too.
- **The whole euro area.** `EWG` holds German shares only.
- **The funds' local closes.** They trade in New York hours, so their prices already hold some of the next day's news in Sydney, London and Frankfurt.

## Wanted

The spec's `wanted` lists country total-market indices, each in its own currency.

## The earlier members' dates

`fx-month-end-equity-hedge` and `fx-month-end-hedge-reversal` use `month_end(weekdays)` alone, so the missing Friday bar affects them as well from August 2010. The second skips the months that end on a Monday, and holds two bars in those that end on a Tuesday. #4811 asked for the fix and their rerun.

**Fixed on 2026-12-29 (#4811).** `month_end(weekdays)` now counts a pair's Sunday bar as its Friday, and both units were rerun. They stay rejected. This unit's spec picks the same bars under the new count, so its returns are the same. Its deflated Sharpe ratio is now 0.204, not 0.198, because the returns of the family's other two trials changed.

## Literature

Issue #1857 already asks for the review of Melvin and Prins (2015). No new source was read.
