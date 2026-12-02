# Long Treasuries in the last days of the month

Draw `draw-1202045249`: a revise draw for `treasury-month-end` (daily, bonds). It is a new trial in that family, and `treasury-month-end` stays published unchanged. This thesis was written before any test.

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
