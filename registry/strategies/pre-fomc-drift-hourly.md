# The pre-FOMC drift on SPY, in the paper's own window on hourly bars

Draw `draw-1204232817`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

It is a new trial in the `pre-fomc-drift` family: the same claim as `pre-fomc-drift`, which holds SPY from close to close on the statement's day and so also takes the reaction to the statement. This unit holds only the window before the statement, as the paper does.

## The claim

The S&P 500 rises in the 24 hours before each scheduled FOMC statement, and the rise ends before the statement. So holding SPY from the afternoon of the day before a scheduled statement until shortly before its release, and three-month bills at all other times, earns a mean return above bills. Its return for each unit of risk is higher than that of SPY bought and held over the same years.

## The mechanism

Lucca and Moench find the drift and do not find a full explanation. Two that they discuss: investors demand a premium to hold stocks into a decision that can move the whole market, and the premium is paid in the hours before it, not at the release. Or the market prices in an expected easing before the release, and the Fed has met that expectation more often than not since 1994. The people who lose to the rule are those who sell or stay short into a scheduled statement.

The risk to the claim is decay. The paper's working version came out in 2011, and the daily check in `docs/literature/pre-fomc-drift.md` finds the close-to-close return on the statement's day near that of any other day since 2016. That check includes the reaction to the statement. The window before the statement, which the paper uses, was not tested there. This unit tests it.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. Its intraday sample runs from September 1994 to March 2011, so its sample end is 2011-03-31, as the family's spec gives. It was published in 2015. In that sample, the S&P 500 rose 49 bps on average from 14:00 on the day before to 14:00 on the day, with t over 4.5. Its strategy buys the index at 14:00 on the day before and sells 15 minutes before the statement.

## The exact rule

- Ticker: SPY. Its hourly bars come from Alpha Vantage's regular session (#1360). The bars start at 09:30, 10:30 and so on to 15:30 New York time.
- Horizon: hourly. Benchmark: cash (three-month bills), as the paper measures an excess return.
- Dates: the macro calendar's `fomc.statement`, with its scheduled time (14:15 New York time to 2012, and 14:00 from 2013). A scheduled meeting is known from 1 January of its year, so the dates have no look-ahead.
- Condition: `before(fomc.statement, lead_hours: 24) and not before(fomc.statement, cutoff_hours: 2)`. This is the window of `fomc-pre-window-tlt`, on SPY. The book enters about 24 hours before the statement and exits at the close of the 12:30 bar, at 13:30, before the statement. The bar that starts at 13:30 ends after a 14:00 statement, so the last bar before the statement is the 12:30 bar. That moves the paper's window half an hour earlier.
- Sizing: SPY long at one unit of capital in the window, and bills otherwise.

The parameters were taken from the paper and from `fomc-pre-window-tlt`, and were not tuned.

## The result expected, and what refutes it

Expected: a mean return a window above bills, smaller after 2011 than in the paper's 49 bps, and a deflated Sharpe ratio below the harness's level, because about 160 statements in 20 years can't show a small edge (`docs/literature/pre-fomc-drift.md`, point 3).

Refuted if the mean excess return a window after the source's date is at or below zero.
