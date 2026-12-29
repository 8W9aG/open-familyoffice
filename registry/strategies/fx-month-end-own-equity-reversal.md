# Fade the month-end currency hedge, on each country's own equities, after a large gap only

Draw `draw-1229014452`: a revise draw for a daily strategy in the fx market, on `fx-month-end-equity-hedge`. This is the third trial in that unit's family. This thesis was written before any test of this rule.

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

The spec now has two changes, both made before its second run:

- **The gap is over the last 20 bars,** the parent's window, not from the month's first bar. It is the change in the ratio of the fund, in the pair's currency, to `SPY`.
- **The day is found from two counts,** `month_end(all)` and `month_end(weekdays)`. The rule acts so that it fills at the last close before the next month's first weekday, and holds that weekday, in every month.

The pairs, funds, side, day, 2% gap and size are as in the thesis. The first run still counts as a look at the data. So this unit has used two trials, and the family four, one more than the harness counts.
