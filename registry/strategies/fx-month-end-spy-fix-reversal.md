# After the month-end fix, against the side of SPY's month

Draw `draw-1230180125`: a revise draw for a daily strategy in the fx market, on `fx-month-end-own-equity-reversal`. This is the fourth trial in the family of `fx-month-end-equity-hedge`. This thesis was written before any test of this rule.

## In brief

- **Claim:** The euro's and the pound's move into the month-end London fix, on the side of SPY's month, is partly given back by noon on the next weekday.
- **Rule:** From the month's last London fix to noon on the next weekday, hold EURUSD and GBPUSD short if SPY rose that month and long if it fell, else bills.
- **Result:** Sharpe +0.13 and +2.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 6.5%; rejected.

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

## The test

`uv run python scripts/backtest.py fx-month-end-spy-fix-reversal`, on Dukascopy's hourly bars from 2003-05-05 to 2026-12-30 (147,707 periods). Idle cash earned the three-month bill rate, and a held pair earned or paid its carry. A fill paid half of the bar's quoted spread or of 1 bp, whichever is wider, and IBKR's spot-FX commission. The unit was run once, and the rule did not change after the thesis.

Before the run, the hold was checked on the calendar alone, without prices. All 283 month-ends have a position, and 263 of them close at noon. The others close from one hour before to three hours after noon, around holidays, clock changes and missing bars.

## The result

**Rejected.** The record is `backtests/fx-month-end-spy-fix-reversal.json`. Its figures are net of costs and before UK tax.

| | Strategy, net | Bills |
| --- | --- | --- |
| Total | +59.8% | +52.7% |
| Return a year | +2.0% | +1.8% |
| Volatility | 1.5% | 0.1% |
| Sharpe ratio over bills | +0.14 | |
| Max drawdown | -6.5% | 0.0% |

- **The checks.** The deflated Sharpe ratio is 0.037 over the family's 4 trials, against the level 0.95. StepM doesn't reject a zero alpha. The monthly Sharpe gap over bills has a one-sided p of 0.24, against the level of 10%. The same exposure at random times did as well in 29% of draws.
- **Costs.** They came to 8.5% of capital, about 3.0 basis points a month-end, against the 2 to 2.7 expected. About 1.7 basis points a month-end over bills was left after them.
- **After the source.** Only 42 hours fall after 2026-12-28, and the rule held nothing in them. So nothing here is out of sample.

**The move before costs.** A separate check on the same bars, outside the harness, gives the mean over 283 month-ends, in basis points. The push is the hour from 15:00 to 16:00 on the side of SPY's month. The reversal is the move from 16:00 to noon against it.

| Month-ends | Push, EURUSD | Push, GBPUSD | Reversal, EURUSD | Reversal, GBPUSD | Reversal, the book |
| --- | --- | --- | --- | --- | --- |
| All 283 | +3.5 (t = 2.5) | +8.7 (t = 5.2) | +7.3 (t = 2.8) | +1.1 (t = 0.3) | +4.2 (t = 1.6) |
| To 2012 (116) | +5.8 (t = 2.5) | +9.1 (t = 3.1) | +7.2 (t = 1.6) | -3.9 (t = -0.7) | +1.6 (t = 0.4) |
| After 2012 (167) | +2.0 (t = 1.1) | +8.4 (t = 4.3) | +7.4 (t = 2.5) | +4.6 (t = 1.2) | +6.0 (t = 2.0) |
| From 2020 (83) | -0.6 (t = -0.2) | +4.8 (t = 1.5) | +3.6 (t = 0.8) | +0.5 (t = 0.1) | +2.0 (t = 0.5) |

- **By its own test, the thesis isn't refuted.** The mean before costs is above 0, and near the 4 basis points that the source implies. But a t of 1.6 can't tell it from 0.
- **The mechanism isn't supported.** The reversal should be largest where the push is. The pound has the larger push and gives almost none of it back. The euro has the smaller push, and moves back by twice as much as it was pushed.
- **The signal adds nothing.** The same hours held always short earned +5.3 basis points (t = 2.0), more than the rule's +4.2. SPY rose in 185 of the 283 months, so the rule is short in most of them. In the months after a rise, it earned +7.2 (t = 2.2). In the 98 months after a fall, when it is long, it lost 1.6 (t = -0.4). So what it earned is a rise of the dollar after the month-end fix, whatever SPY did.
- **That rise belongs to the month-end.** On the other weekdays, the same hours held always short earned -0.4 basis points (t = -0.7, 5,572 days). This was found after the test. A unit that trades it would carry this look as hindsight, and `usd-fix-reversal-month-end` has traded nearly the opposite side after the fix: it is long the euro and the pound then.

With this unit, the family has tried the reversal with three signals, on daily and on hourly bars. None separates it from 0 after costs. The next revision should not try another equity signal.

## What the unit had to do without

- **A clean test.** The signal was chosen on the same month-ends. Only later ones can test it.
- **Dividends.** The rule reads SPY's price. SPY pays about 0.4% four times a year, so in a nearly flat month the sign can be wrong.
- **SPY's price at the time of the fix.** The signal is read at 15:00 London time, half an hour after New York opens in most months. So it is the close of the day before.
- **A holiday calendar.** `month_end(weekdays)` counts an exchange holiday as a weekday.

No dataset is listed under `wanted`. The euro's move is larger than the push it should undo, so finer prices or a better equity index would not repair the mechanism.

## The family

The three earlier members were rerun as of their records' own times, to count the fourth trial. All stay rejected.

## Literature

Issue #1857 already asks for the review of Melvin and Prins (2015). Serfaty (2026) has its page. No new source was read.
