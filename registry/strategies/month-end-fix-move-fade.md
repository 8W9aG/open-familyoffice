# Fade the euro's and the pound's own move into the month-end fix

## In brief

- **Claim:** At month-end, the euro and the pound give back much of their move in the hour before the London 4 p.m. fix.
- **Rule:** On the month's last weekday, hold EURUSD and GBPUSD each against its own 15:00 to 16:00 move, from 17:00 London time to noon on the next weekday, else bills.
- **Result:** +1.9% a year against bills' +1.8% a year from 2003 to 2026, Sharpe +0.11, with a drawdown of 2.7%; rejected.

## The claim

On the month's last weekday, EURUSD and GBPUSD give back much of the move that they make in the hour before the London 4 p.m. fix. So a position against each pair's own move in that hour, held from 17:00 London time to noon on the next weekday, earns more than its costs and more than bills.

## What failed before, and what this revision changes

It is a `revise` draw (`draw-1223075906`) on hourly `fx`, on `usd-fix-reversal-euro-pound`. It is the fourth trial in the family of `usd-european-fix-reversal` (#1217). The three earlier members are all rejected:

- `usd-european-fix-reversal` and `usd-fix-reversal-euro-pound` hold a fixed side in two windows on every weekday. Their four fills a day cost more than the move pays, and each lost all its capital.
- `usd-fix-reversal-month-end` holds the same windows and sides on the month's last weekday only. The cut in fills worked: the costs fell from more than 100% of capital to 31% (rerun of 2026-12-20). But the move before costs was a little below zero.

So two things failed: the number of fills, and then the fixed side. The month-end write-up names a cause for the second: "the month-end move takes its sign from the month's equity returns" (Melvin and Prins). A rule that is always long the dollar before the fix and always short after it is on the wrong side in about half of the months.

This revision keeps the pairs and the month-end day, and changes the side and the hours held:

- **The side comes from the move itself.** Each pair is held against its own return from 15:00 to 16:00 London time. That move shows the side of the net fixing order, whatever caused it.
- **It holds the reversal only.** One position a month in each pair, so two fills in place of four. The hold ends at noon on the next weekday, the time to which the source measures the reversal.

**What was known before the test.** These results came before this thesis, so it isn't blind to the data:

- `fx-month-end-hedge-reversal` (another family) trades the same reversal on daily closes, with its side from SPY against EFA. It was rejected. A check in its write-up found a mean of +4.2 bp before costs on the first weekday of the month (t = 1.15).
- No unit has taken its side from the pair's own move into the fix, and no result of that rule was seen.

## The mechanism

Funds that hedge foreign equities, and index funds that are valued at the fix, send orders to be filled at the London 4 p.m. fix on the month's last trading day. Dealers know the orders before the fix and trade ahead of them to cover themselves. The price moves with the net order into the fix. After the fix, the order is gone, and the price moves back as other traders take the dealers' inventory. The customers who must trade at the fix lose: they buy at a price that their own orders pushed up. A trader who takes the other side after the fix supplies liquidity and earns part of that cost.

Two reasons to expect less than the source finds:

- **The fill is one hour late.** The harness fills one bar after the newest close that a rule reads. The rule reads the 16:00 price, so it fills at 17:00. It misses the first hour of the reversal, which may be the largest part.
- **The pattern is public.** Both sources were public by 2015.

## The sources

- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72. The main source, as the write-ups of `fx-month-end-equity-hedge` and `fx-month-end-hedge-reversal` quote it. On end-of-month days, "72% of the price movement in the hour leading up to the fix has been reversed before noon of the next day". Its intraday data run from 2004-04-28 to 2012-12-31, so its sample end is 2012-12-31. It was published in 2015.
- Evans, M. D. D. (2014). Forex trading and the WMR fix, as the same write-ups quote it. Rates move about ±15 bp between 15:45 and 16:00 on month-end days, and the moves reverse after the fix, in 21 pairs from 2004 to 2013.
- Krohn, Mueller and Whelan (2021), the family's first source: dealers' inventory risk moves the dollar into the fixes and back after them.

This run read no external page (an unattended run, #1528).

## What the dependency graph says

Nothing that bears on the rule. The graph is built from daily closes, so its edges give lags in days, and section 4 of `docs/tickers/EURUSD.md` says that the latest build has no usable edge into `EURUSD`. `GBPUSD` has no report. The rule acts on hours of one day a month and uses no edge. It neither agrees nor disagrees with one.

## The exact rule

- Tickers: `EURUSD` and `GBPUSD`, Dukascopy's hourly mid bars from 2003.
- Horizon: hourly.
- The signal: at 16:00 London time on the month's last weekday (`month_end(weekdays) <= $last`, `last: 1`), each pair's return over its last bar (`one: 1`), which is the move from 15:00 to 16:00.
- The side: short the pair after a rise, long after a fall. A move of exactly zero gives no position.
- The hold: `hold: 19` bars. The rule acts at 16:00, fills at 17:00 (*When a rule acts*, `registry/README.md`), and closes at noon London time on the next weekday. When the last weekday is a Friday, the 19 bars run over the weekend to about noon on Monday.
- Sizing: `side: sign`, equal weights, half of the book in each pair. Bills at all other times.
- Benchmark: cash (three-month bills).
- Costs: each bar's quoted spread or 1 bp, whichever is wider, IBKR's spot-FX commission, and the pairs' carry (`fxcarry`).
- Parameters: `one`, `last`, `from: 16`, `to: 17` and `hold` all come from the source. None was tuned. There is no threshold on the size of the move, because the source gives none.

## The result expected, and what refutes it

Expected: a positive move before costs of a few basis points a month, against about 2.5 to 3 bp of costs for the two fills. So the return is near that of bills. A DSR of 0.95 over the family's four trials is unlikely, because the rule holds a position for less than 3% of the hours. The most likely label is rejected, with a much smaller loss than the earlier members.

Refuted: a mean return before costs on the hours held that isn't positive. That says that the reversal isn't there after 17:00. A positive move that is smaller than the costs supports the mechanism and rejects the trade. A mean excess after 2012-12-31 that isn't above 0 says that the edge didn't last after the source.

## The test

`uv run python scripts/backtest.py month-end-fix-move-fade`, on Dukascopy's hourly `EURUSD` and `GBPUSD` mid bars from 2003-05-05 to 2026-12-23 (147,598 periods). Idle cash earned the three-month bill rate, a held pair earned or paid its carry, and a fill paid half of the bar's quoted spread or of 1 bp, whichever is wider, and IBKR's spot-FX commission. The record is `backtests/month-end-fix-move-fade.json`.

**The unit was run three times, and only the last run counts.** The rule's signal, side, hours and pairs were the same in each run. The two changes made the harness do what the thesis states, but they came after a result was seen:

1. **The first run hit an error in the harness.** It cut each fill to 10% of Dukascopy's own volume. So a position took about 18 hours to build and as many to close, and the costs were 41% of capital. #3910 removed that cut, and the 16 records it changed were rerun. No verdict changed.
2. **The second run had no buffer.** The harness set each position back to exactly half of the book every hour. That made 10,192 small trades of about USD 45, and each paid the minimum commission of USD 2. They were 78% of the costs. The run gave +1.2% a year and a Sharpe ratio of −0.46, rejected.
3. **The third run has `buffer: 0.10`,** so a position stays as it was opened. The thesis says "two fills in place of four", which the second run didn't do.

## The result

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's four trials. StepM doesn't reject a zero alpha. The test of the monthly Sharpe gap over bills gives a one-sided p of 0.31, against the level of 10%.

| Metric | This revision, net | Bills |
| --- | --- | --- |
| Total | +57.1% | +52.5% |
| A year | +1.9% | +1.8% |
| Volatility | 1.2% | 0.1% |
| Sharpe ratio over bills | +0.11 | n/a |
| Max drawdown | −2.7% | 0.0% |
| Costs, share of capital | 9.2% | |

It held a position in 3.6% of the hours, at full size, on 283 month-ends.

**The move a month-end, as a share of the book,** from the record's returns over bills and the run's own trades:

| Month-ends | Before costs | t | Costs | After costs | t |
| --- | --- | --- | --- | --- | --- |
| All 283 | +3.8 bp | 1.8 | 2.7 bp | +1.1 bp | 0.5 |
| To 2012 (116) | +3.3 bp | 0.9 | 2.7 bp | +0.6 bp | 0.2 |
| After 2012 (167) | +4.2 bp | 1.7 | 2.7 bp | +1.4 bp | 0.6 |

**The thesis was not refuted, but the test doesn't prove it.**

- **The reversal has the expected sign and size.** Before costs, the pairs gave back 3.8 bp a month on average, and 57% of the month-ends were positive. That is what the thesis expected, "a few basis points a month". But t = 1.8 on 283 month-ends is not strong evidence, and the family has four trials.
- **It is far less than the source's 72%.** The average move in the hour before the fix was 20 bp, so the rule caught about a fifth of it before costs. A separate check on the same bars finds that the hour from 16:00 to 17:00, which the rule misses, gave back only 0.6 bp more (t = 0.8). So the late fill doesn't explain the gap.
- **The costs take most of it.** They are 2.7 bp a month, as expected. What is left is +0.1% a year over bills.

**After the source.** The mean excess over bills is above 0 on both sides of the source's sample end (2012-12-31), so the `after the source` check passes. The edge after 2012 is too small to tell from 0.

**The family.** It is the first of the four members to end above bills. `usd-fix-reversal-month-end`, on the same days and pairs, earned +0.8% a year. That member has twice the fills and no buffer, so the comparison doesn't show how much the new side adds. The other three were rerun to count the fourth trial, and all stay rejected. They have no buffer, so a part of their costs is probably the same hourly small trades. That wasn't measured.

## What it had to do without

- **A fill at the fix.** On hourly bars, the first fill after the 16:00 price is at 17:00.
- **A long list of events.** One trade a month gives 283 month-ends in 23 years. At 3.8 bp a month and this volatility, a t of 3 would take about 750.
- **A holiday calendar.** `month_end(weekdays)` counts an exchange holiday as a weekday.
- **The size of the order.** The sign of the hour's move stands in for the net fixing order. A small move is traded like a large one, because the source gives no threshold, and one chosen here would be fitted.

## Datasets wanted

None. Minute bars would let the rule fill at the fix, but the hour that it misses holds only about 0.6 bp.

## Literature issues opened

None. Issues #1857 (Melvin and Prins), #1858 (Evans) and #1740 (Krohn, Mueller and Whelan) already ask for their reviews.
