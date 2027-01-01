# The pound over the London day before the month-end fix, on the sign of SPY's month

Draw `draw-0101101043`: a revise draw for an hourly strategy in the fx market, on `month-end-fix-gbp-spy-hour`. It is the seventh trial in the family of `usd-european-fix-reversal` (#1217). This thesis was written before any test of this rule.

## In brief

- **Claim:** On the month's last weekday, the pound moves to the side of SPY's month from the start of the London day.
- **Rule:** On that day, hold GBPUSD from 08:00 to 16:00 London time, long if SPY is up for the month and short if down, else bills.
- **Result:** Sharpe +0.61 and +2.8% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 3.4%; rejected.

## The claim

On the month's last weekday, the pound moves to the side of SPY's month from the start of the London day, not only in the last hour before the 4 p.m. fix. So a position in GBPUSD from 08:00 to 16:00 London time, long when SPY is up for the month to the day before and short when it is down, earns more than the one-hour position, for the same two fills.

## What failed before, and what this revision changes

`month-end-fix-gbp-spy-hour` holds the same pair on the same side, from 15:00 to 16:00 only. It earned +7.0 bp a trade after costs (t = 4.2), and it was rejected. Its write-up names three causes:

- **It held almost nothing.** One hour a month is a mean gross exposure of 0.19%, under the harness's least of 1%.
- **Its return is thin over the whole sample.** 283 hours in 147,662 give a DSR of 0.007 and a monthly Sharpe gap with p = 0.18.
- **Its evidence is hindsight.** The side and the pair were picked on the same bars.

This revision changes one thing, the time of entry: 08:00 London time in place of 15:00. The exit, the pair, the side and the two fills a month stay. Eight hours a month is a mean exposure of about 1.5%. The change is not free: seven more hours add noise, so they help only if they add return.

The other five members are also rejected. They hold fixed sides, the pair's own move, or the gap between SPY and EFA.

## The mechanism

UK and European funds that hedge US equities are short dollars forward. After a month in which US equities rose, the hedge is too small, and they sell dollars for pounds at the fix on the month's last trading day. After a fall, they buy dollars back. SPY's close on the day before already gives the side of that order. Banks' currency desks are at work from about 08:00 London time. A desk that expects the order has no reason to wait until 15:00, and a fund that wants to limit its price impact can spread its order over the day. So a part of the move should come before the last hour. The hedgers lose: they trade at a known time and in a known direction.

Reasons to expect less:

- **Desks may hold no position for seven hours** ahead of an order whose size they don't know. Then the move stays in the last hour, and the earlier hours add only noise.
- **Always long earned most of the one-hour effect:** 5.9 of 8.6 bp (#4768). The side of SPY's month may say little.
- **The pattern is public** since 2015 at the latest.

## The sources

- Serfaty, S. (2026), from `docs/literature/costs-first-locked-rules.md`: GBPUSD at the month-end London fix on the sign of the S&P 500's month to date, from 2013 to 2026, has a profit factor of 2.15 (t = 3.7). Its draft is dated 2026-11-30.
- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72, as the family's write-ups quote it. It measures the hour before the fix. It is not a source for the earlier hours.
- The write-up of `month-end-fix-gbp-spy-hour` and #4768, which saw the last hour on these bars to 2026-12-28.

No source here gives the 08:00 entry. It is this unit's own choice, from the start of the London day. This run read no external page (an unattended run, #1528).

**What was known before the test.** The last hour's result is known: about +8.5 bp before costs. The return from 08:00 to 15:00 on this side was not looked at. So that part of the test is new, and it decides the thesis. `source.sample_end` is 2026-12-28, as in the parent, because the side and the pair carry hindsight up to that date.

## What the dependency graph says

Nothing that bears on the rule. `GBPUSD` has no research report, and the committed graph files name no edge into it. The graph reads daily and slower series. This rule acts on eight hours of one day a month, and uses no edge.

## The exact rule

- Ticker: `GBPUSD`, Dukascopy's hourly mid bars from 2003. `SPY` is read, not traded, from Alpha Vantage's hourly bars.
- Entry: on the month's last weekday (`month_end(weekdays) <= 1`), the rule acts at 07:00 London time and fills at 08:00.
- Side: long when SPY's last close is above its last close at the month's first bar, and short when it is below. The side is read once, at 07:00, and kept to the exit.
- Exit: at 16:00 London time, after 8 bars.
- Size: the whole book. A buffer of 10% keeps the position as it was opened, so it has two fills a month. Bills at all other times.
- Benchmark: cash (three-month bills).
- Parameters: `month: 1`, `last: 1`, `from: 7`, `to: 8`, `hold: 8`, `buffer: 0.10`. None is tuned, and there is no sweep.

## The result expected, and what refutes it

Expected: about +10 to +12 bp a month before costs, of which 2 to 4 bp come from 08:00 to 15:00, and about 1.5 bp of costs. Eight hours of the pound have a volatility of about 45 bp, so the Sharpe ratio is likely below the parent's +0.84. The family has two members that lost heavily every day, and they widen the DSR's bar. So the most likely label is rejected.

Refuted: a mean return before costs from 08:00 to 15:00 that isn't above 0. That says that the move is in the last hour only, and the earlier entry adds only noise. A mean above 0 with a t-statistic under 2 gives the thesis weak support at most.

## The test

`uv run python scripts/backtest.py gbp-spy-london-day-month-end --verbose`, on Dukascopy's hourly `GBPUSD` mid bars and Alpha Vantage's hourly `SPY` bars from 2003-05-05 to 2026-12-31 (147,727 periods). Idle cash earned the three-month bill rate, a held position earned or paid its carry, and a fill paid half of the bar's quoted spread or of 1 bp, whichever is wider, and IBKR's spot-FX commission. The unit ran once, and the rule did not change after the thesis. The record is `backtests/gbp-spy-london-day-month-end.json`.

## The result

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's seven trials. StepM doesn't reject a zero alpha. The monthly Sharpe gap over bills has a one-sided p of 0.11, and the level is 0.10.

| Metric | This revision, net | Bills |
| --- | --- | --- |
| Total | +92.9% | +52.7% |
| A year | +2.8% | +1.8% |
| Volatility | 1.7% | 0.1% |
| Sharpe ratio over bills | +0.61 | n/a |
| Max drawdown | −3.4% | 0.0% |
| Costs, share of capital | 6.2% | |

These figures are net of costs and before UK tax. The rule held 284 positions of eight hours each. Each earned 8.4 bp over bills after costs.

**The revision fixed the exposure, and nothing else.** Mean gross exposure is 1.54%, so the `position` check now passes. The return rose from the parent's +2.7% a year to +2.8%, and the volatility rose from 1.0% to 1.7%. So the Sharpe ratio fell from +0.84 to +0.61.

**The thesis has weak support at most.** A separate check on the same bars, outside the harness, splits the day (283 month-ends from June 2003 to December 2026, before costs, on the side of SPY's month):

| Month-ends | 08:00 to 15:00, new | 15:00 to 16:00, known |
| --- | --- | --- |
| All 283 | +1.6 bp (t = 0.7) | +8.6 bp (t = 5.1) |
| Always long, all 283 | +0.6 bp (t = 0.3) | +5.9 bp (t = 3.5) |

The thesis named two lines in advance. A mean from 08:00 to 15:00 that isn't above 0 refutes it, and a t-statistic under 2 is weak support at most. The mean is above 0, and the t-statistic is 0.7. A true drift of 0 fits these numbers, and so does one of 5 bp. What they do show is that five sixths of the day's move comes in the last of its eight hours. That fits dealers who wait for the order, not desks that trade ahead of it from the morning.

**The single hours say no more.** From 11:00 to 12:00 the pound moved 2.7 bp to the side of SPY's month (t = 3.6), and four of the other six new hours moved against it. That hour is the best of seven, seen after the test, and no mechanism here names it. It is not a reason for an entry at 11:00.

**After the source.** One month-end, 31 December 2026, falls after 2026-12-28. The harness calls that too short to judge. The rule lost about 16 bp on it.

**The pool candidate check** passes (2,272 hours in the market, null p = 0.001, in-market PSR 0.999). The pass rests on the last hour, which the parent already holds, and that hour was picked with hindsight. So this unit gives a pool nothing that the parent doesn't.

**The family.** It now counts seven trials. The other six members were rerun as of their records' own times, and all stay rejected.

**What a next revision should not do.** It should not choose other hours on these bars. The family has now looked at the whole London day before the fix, and only the last hour pays. Only month-ends after 2026-12-28 can test that hour.

## What it had to do without

- **Month-ends that nobody has seen.** One has passed since the parent's test.
- **Minute bars.** An hourly bar can't say when in the last hour the move starts.
- **An exchange holiday calendar.** `month_end(weekdays)` counts a bank holiday as a weekday, and some desks close early on 31 December.
- **Order flow.** Nothing here sees the hedgers' orders. SPY's month stands in for them.

## Datasets wanted

None beyond those that the family's other members name.

## Literature issues opened

None. #1857 already asks for a review of Melvin and Prins (2015), and Serfaty (2026) has its page.
