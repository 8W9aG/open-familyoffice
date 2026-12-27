# Long Treasuries in the last days of the month

Draw `draw-1202045249`: a revise draw for `treasury-month-end` (daily, bonds). It is a new trial in that family, and `treasury-month-end` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The month-end rise in Treasuries is larger in long bonds, so hold TLT in place of IEF.
- **Rule:** Hold TLT while three or fewer trading days remain in the calendar month, else bills.
- **Result:** Sharpe +0.02 against TLT's +0.15 from 2002 to 2026, with a drawdown of 21% against 49%; rejected.

## What failed in `treasury-month-end`

It held IEF, the 7–10 year Treasury ETF, over the last 3 weekdays of each month, and bills otherwise. It was rejected: a DSR of 0.692, and +0.2% a year net, below bills. Before costs, the held days beat bills, but costs took 88% of that Sharpe ratio. IEF has no quoted spread in the registry, so its spread came from the range estimator, which #1175 found measures volatility, not the spread.

## The claim

The same rule on TLT, the 20+ year Treasury ETF, earns more than bills after costs. TLT has a quoted spread of 1 basis point in the registry, so its costs are real ones, and its longer duration turns the same month-end fall in yields into a larger price gain.

## The mechanism

As in `treasury-month-end`: at each month's end, bond indices add newly issued securities and lengthen their duration, so index funds buy duration before the close. That demand falls on long bonds as well as on 10-year notes. A long bond's price moves about twice as much as a 10-year note's for the same change in yield, so the month-end price gain is larger, while a fill costs the same 1 basis point.

## The sources

- Hartley and Schwarz (2019) and the New York Fed's Liberty Street post (2024), as `treasury-month-end` cites them. #1207 holds their review. Their effect is measured at the 10-year maturity. Whether it is as large in yield at 20+ years is untested here.
- TLT's quoted spread in the registry: 1 bp, from the issuer's 30-day median, checked on 2026-11-29.

## The exact rule

`treasury-month-end`'s rule with one change: the ticker is TLT, not IEF. Hold TLT while `month_end(weekdays) <= $days`, with `days: 3`, and bills otherwise. Benchmark: TLT bought and held. The rule's shape is unchanged, so it is a trial in the same family.

## The result expected, and what refutes it

Expected: a positive mean excess over bills after costs.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py treasury-month-end-tlt`, on Yahoo's daily TLT from 2002-07-31 to 2026-12-01 (6,124 periods), with TLT's quoted 1 bp spread, idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate, provisionally.** The deflated Sharpe ratio is 0.963 against the level 0.95, but "over 1 trial". Its family holds at least two: `treasury-month-end` on IEF was the first. The ledger keys trials by unit id, so a revision saved as a new unit counts only its own runs (#1217). With two trials the bar is higher, and a margin of 0.013 may not clear it. StepM rejects a zero alpha. The mean excess over TLT after costs and tax is −0.000036 a period, so it isn't a paper trade.

| Metric | Strategy, net | TLT bought and held | `treasury-month-end` on IEF, net |
| --- | --- | --- | --- |
| Total | +58.0% | +76.6% | +5.9% |
| A year | +1.9% | +2.4% | +0.2% |
| Volatility | 5.7% | 8.9% | 2.7% |
| Sharpe ratio | +0.36 | +0.31 | +0.10 |
| Max drawdown | −20.9% | −34.5% | −18.6% |
| Costs, a share of capital | 7.2% | | 47.8% |
| Costs' share of the Sharpe ratio | 13% | | 88% |

Mean gross exposure was 13.9%, about 3 days in 21.

**The thesis held.** It named a mean excess over bills after costs at or below zero, or a DSR under the level, as refutations. Neither applies: its Sharpe ratio over the bill rate is positive, and the DSR clears 0.95 as the harness counts it. On TLT, with a quoted spread, the costs fell from 88% of the Sharpe ratio to 13%. The rule earned a Sharpe ratio above holding TLT, while in the market a seventh of the time.

**How much of that is the spread, and how much the duration, wasn't separated.** IEF's spread was estimated from ranges and TLT's is quoted. A run of IEF with a quoted spread would split the two.

## What it did without

- **The family's trial count.** The DSR counts 1 trial, not the family's 2 or more (#1217).
- **An exchange holiday calendar.** The count is of weekdays (#1203).
- **A split at 2015.** The New York Fed finds the effect grew after 2015, which wasn't tested.

## Literature issues opened

None new. #1207 holds the review of Hartley & Schwarz (2019). Issue #1217, not literature: revisions' DSR counts 1 trial.

## Update, 2026-12-02: the family's trials

The backtest now counts the trials of the whole family, `treasury-month-end` and this revision (#1217). The DSR fell from 0.963 over 1 trial to 0.906 over 2, under the level 0.95. StepM on alpha now tests both trials, and it does not reject this one against zero. **The verdict changed from candidate to rejected.** The returns did not change: the Sharpe ratio is 0.0227 a period, as before. The month-end pattern is still there, but the evidence is not strong enough once the first test, on IEF, counts.

## Note, 2026-12-27: the rule held other days than the thesis names

The thesis is to hold the last three trading days through the month's last close. The rule did not do that. A daily rule reads the bars closed by the start of day d, fills at d's close, and earns the return of day d + 1. So `month_end(weekdays) <= 3` earned the return of the month's last session and of the first two sessions of the next month. In the record, the 851 held sessions are 266 last sessions, 292 first sessions and 293 second sessions. So this result does not test the thesis, for or against. The text above describes the days wrongly, and the verdict stays *rejected*.

`tlt-month-end-last-three-sessions` tests the thesis on the right days, on TLT. It is rejected too, with a deflated Sharpe ratio of 0.680 over the family's seven trials.
