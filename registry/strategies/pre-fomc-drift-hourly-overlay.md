# The pre-FOMC drift as an hourly overlay on SPY

Draw `draw-1211003415`: a revise draw for an hourly strategy in the equities market, on `pre-fomc-drift-hourly`. This thesis was written before any test.

It is a new trial in the `pre-fomc-drift` family, the family of `pre-fomc-drift-hourly`.

## The claim

Holding SPY always, and a second unit of SPY only in the hours before each scheduled FOMC statement, earns a higher Sharpe ratio than SPY bought and held. The extra unit takes the pre-statement drift and adds it to SPY's return, not in place of it.

## What failed before, and what this trial changes

- `pre-fomc-drift-hourly` found the drift in the window before the statement: +11.7 bp a window over bills after March 2011, with t = 2.24, and the label paper trade. But it holds SPY only 2.3% of the time. It earns 1.8% a year over bills, and SPY bought and held earns more (the competitor warning). It is not a use of capital on its own.
- `pre-fomc-drift-overlay` holds SPY always and adds a second unit on daily bars, from the close before the statement's day to its close. So its extra unit also takes the reaction to the statement, which adds variance and is not part of the claim. It was rejected, with a DSR of 0.940. Its `wanted` entry asks for intraday prices, so that the extra unit can be held before the statement only.

This trial is the overlay that the daily member asked for, on the hourly bars that the hourly member used. The extra unit is held in the hourly member's window only, and the base unit of SPY earns the equity premium at all other times.

## The mechanism

As in the family: Lucca and Moench find that the S&P 500 rises in the day before a scheduled FOMC statement. Their candidate explanations are a premium paid in the hours before a decision that can move the whole market, or an easing priced in before the release. The people who lose to the rule are those who sell or stay short into a scheduled statement. The extra unit is borrowed, so it pays the bill rate plus the margin spread for about 2.3% of the hours, which is small against a drift of about 12 bp a window.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. Its intraday sample ends on 2011-03-31, and it was published in 2015, as the family's specs give.

## What the dependency graph says

SPY has no ticker report in `docs/tickers/`. The rule reads only the macro calendar's scheduled statement times, and not a series that the graph links to SPY. So the thesis uses no graph edge, and agrees or disagrees with none.

## The exact rule

- Ticker: SPY, on Alpha Vantage's hourly bars of the regular session (#1360), from 2000. Benchmark: SPY bought and held. Leverage: 2.
- Window: `before(fomc.statement, lead_hours: 24) and not before(fomc.statement, cutoff_hours: 2)`, from `pre-fomc-drift-hourly`. The book adds the unit at the close of the 14:30 bar on the day before, at 15:30, and takes it off at the close of the 12:30 bar, at 13:30 on the statement's day, before the statement.
- Sizing: SPY long at a gross of 2, multiplied by a `scale` of (2 − not(window)) / 2. That is 1, two units, in the window, and 0.5, one unit, at all other times.
- The parameters come from `pre-fomc-drift-hourly` and were not tuned.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above SPY's. The extra unit adds about 1.8% a year at almost no extra volatility, against SPY's volatility of about 19%, so the Sharpe ratio rises by about 0.1. The DSR counts the family's seven trials. The excess over SPY is the extra unit's return less its financing, so its mean is smaller than the hourly member's excess over bills by the margin spread, and its t is similar.

Refuted if the mean excess over SPY after the source's date (2011-03-31) is at or below zero, or if the Sharpe ratio is not above SPY's over the whole test.
