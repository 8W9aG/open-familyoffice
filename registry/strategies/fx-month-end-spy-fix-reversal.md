# After the month-end fix, against the side of SPY's month

Draw `draw-1230180125`: a revise draw for a daily strategy in the fx market, on `fx-month-end-own-equity-reversal`. This is the fourth trial in the family of `fx-month-end-equity-hedge`. This thesis was written before any test of this rule.

## What failed before, and what this revision changes

The three earlier members trade the equity hedgers' order at the month-end London fix on daily bars. All are rejected. The unit that this draw revises names three faults:

- **No push to reverse.** It took its side from each country's fund against SPY. `month-end-fix-equity-hedge-hour`, in another family, found that EURUSD and GBPUSD don't move to the hedgers' side before the fix when that side comes from fund gaps. With no push into the fix, there is nothing to reverse after it.
- **The daily bar starts eight hours after the fix.** A part of the reversal is over before the rule holds a pair.
- **Costs took what there was:** about 3.5 basis points for each position opened and closed, against about 3.4 earned.

It ends: "The next revision in this family should not be another choice of signal or gap on daily bars." This one leaves the daily bars. It keeps the event and the reversal, and changes three things:

- **The side comes from the one signal with a measured push.** That is the sign of SPY's own month, not a gap between two funds.
- **It holds the hours that the source measures,** from the fix at 16:00 London time to noon on the next weekday, on hourly bars. So the spec's horizon is hourly, although the draw's is daily. It still trades once a month and holds for less than a day.
- **It trades only EURUSD and GBPUSD,** the two pairs in which the push was measured, and the two with the smallest spread.

## The claim

When SPY has risen over the month, the euro and the pound rise in the hour before the month-end London fix, and they give a part of that back by noon on the next weekday. When SPY has fallen, they fall and then recover. So a position against the sign of SPY's month, opened at the fix and closed at noon on the next weekday, earns more than its two fills cost, and more than bills.

## The mechanism

A European or UK fund that holds US equities and hedges them is short dollars forward. When US equities rise in the month, its hedge is too small, so it sells dollars at the fix on the month's last trading day. When they fall, it buys dollars back. The order comes at a known time and carries no news about the currency. Dealers move the price to take it on. After the fix the order is gone, and the price comes back as others take the dealers' inventory. The hedgers lose to the rule, because they pay for a fill at the fix. The rule earns a small part of that by supplying liquidity after it.

Reasons to expect less:

- **The push may not be temporary.** If SPY's month tells of news on the dollar that the market is slow to price, the move into the fix stays.
- **`month-end-fix-move-fade` gave back only about a fifth of the hour's move,** where the source finds 72%.
- **The pattern is public** since 2015 at the latest.

## The sources

- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72. The main source, as the family's write-ups quote it: 72% of the move in the hour before the fix is reversed before noon of the next day. Its data end on 2012-12-31, and it was published in 2015.
- Serfaty (2026), from `docs/literature/costs-first-locked-rules.md`: GBPUSD over the month-end fix with the sign of the S&P 500's month to date.

This run read no external page (an unattended run, #1528).

## What was known before the test

This thesis isn't blind to the data.

- **The signal was picked with hindsight.** `month-end-fix-equity-hedge-hour` read the sign of SPY's month after its own signal had failed, on 282 month-ends to November 2026. The hour before the fix moved +8.6 basis points to that side in GBPUSD (t = 5.1) and +3.6 in EURUSD (t = 2.5). `month-end-fix-gbp-spy-hour` then traded the pound's hour.
- **The hours after the fix were read with other signals.** `month-end-fix-move-fade` holds the same two pairs from 17:00 to noon against their own move. It earned 3.8 basis points a month before costs (t = 1.8), and costs took 2.7.
- No result of the hours after the fix with the sign of SPY's month was seen in the write-ups that this run read.

So `source.sample_end` is 2026-12-28, the last day of the look that chose the signal, as #4768 asked for the pound's unit. No period of this test is out of sample.

## What the dependency graph says

Nothing that bears on the rule. Section 4 of `docs/tickers/EURUSD.md` says that the latest build has no usable edge into `EURUSD`. `GBPUSD` has no report. The rule uses no edge.

## The exact rule

- **Tickers:** `EURUSD` and `GBPUSD`, Dukascopy's hourly mid bars from 2003. `SPY` is read, not traded, on Alpha Vantage's hourly bars.
- **The event:** the bar on which the rule acts at 15:00 London time on the month's last weekday (`last: 1`, `from: 15`, `to: 16`). The order fills at 16:00, the time of the fix.
- **The signal:** SPY's last close at the event, less its last close at the month's first bar. It is fixed at the event for the whole hold.
- **The side:** short both pairs when SPY rose, long both when it fell.
- **The hold:** `hold: 20` bars. The last fill is at noon London time on the next weekday. After a Friday, the hold runs over the weekend to about noon on Monday.
- **Size:** half of the book in each pair, and bills at all other times. `buffer: 0.10` keeps a position as it was opened, so there are two fills a month in each pair.
- **Benchmark:** `cash`.
- **Parameters:** the hours and the hold come from the source, and none was tuned. One trial.

## The result expected, and what refutes it

- **Expected:** the push is about 6 basis points a month, the mean of the two pairs. If the source's 72% held, the reversal would be about 4 basis points before costs. If a fifth comes back, as in `month-end-fix-move-fade`, it would be about 1. Two fills cost 2 to 2.7. So the return is near that of bills, and the most likely label is rejected.
- **Refuted:** a mean return before costs on the positions held at or below 0. Then the push that goes with SPY's month isn't a temporary one, and equity hedgers' price pressure doesn't explain it.
