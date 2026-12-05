# The pre-FOMC drift on SPY, in the paper's own window on hourly bars

Draw `draw-1204232817`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

It is a new trial in the `pre-fomc-drift` family: the same claim as `pre-fomc-drift`, which holds SPY from close to close on the statement's day and so also takes the reaction to the statement. This unit holds only the window before the statement, as the paper does.

## In brief

- **Claim:** The S&P 500 rises in the day before a scheduled FOMC statement, and the rise ends before the statement.
- **Rule:** Hold SPY from 15:30 on the day before each scheduled FOMC statement to 13:30 on its day, and bills otherwise.
- **Result:** +3.8% a year against bills' +2.0% from 2000 to 2026, Sharpe +0.76, with a drawdown of 4.9%; paper trade.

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

## The result

The test: `scripts/backtest.py pre-fomc-drift-hourly`, on Alpha Vantage's hourly SPY from 2000-01-03 to 2026-12-03 (47,348 periods), with SPY's quoted spread of 1 bp, IBKR's fees, idle cash at the three-month bill rate, and UK tax.

**Verdict label: paper trade.** The deflated Sharpe ratio is 1.000 against the level 0.95, over the 5 trials of the `pre-fomc-drift` family. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over bills after costs and tax is above 0.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| A year | +3.8% | +2.0% |
| Volatility | 2.3% | |
| Sharpe ratio | +0.76 | |
| Max drawdown | −4.9% | |

The book is in SPY 2.3% of the time. Costs take 5% of its Sharpe ratio before costs.

**When the book holds.** The bars start on the half-hour, and each return is from one bar's close to the next. The book buys at the close of the 14:30 bar, at 15:30 on the day before, and sells at the close of the 12:30 bar, at 13:30 on the day. So it holds the last half-hour of the day before, the night, and the morning to 13:30. The statement, at 14:00 or 14:15, is outside the window. This was checked bar by bar on the statement of 2026-09-16, where SPY fell 1.1% in the bar after the book sold. The window starts 1.5 hours later and ends 30 to 45 minutes earlier than the paper's.

**Each window.** The returns of the 216 windows, less bills, from the recorded series (213 windows have 6 bars; 3 are shorter, on early closes or missing bars):

| Statements | Windows | Mean excess | t | Windows above bills |
| --- | --- | --- | --- | --- |
| 2000 to 2005 | 49 | +20.1 bp | 2.66 | 76% |
| 2006 to March 2011 | 42 | +52.8 bp | 3.10 | 71% |
| April 2011 to 2015 | 39 | +11.1 bp | 1.33 | 49% |
| 2016 to 2020 | 39 | +15.7 bp | 1.70 | 51% |
| 2021 to 2026 | 47 | +9.0 bp | 0.95 | 55% |
| To March 2011 | 91 | +35.2 bp | 3.92 | 74% |
| After March 2011 | 125 | +11.7 bp | 2.24 | 52% |

**The thesis held.** Its refutation was a mean excess at or below zero after the source's date, and the mean excess after March 2011 is +11.7 bp a window, with t = 2.24. The drift is a third of its size in the paper's years, and it has not grown back. Since 2021 it is +9.0 bp, which 47 windows can't tell from zero. In the daily check in `docs/literature/pre-fomc-drift.md`, the close-to-close return on the statement's day was +2.1 bp from 2021 to 2026. So most of what remains is in the hours before the statement, as the paper says, and the statement's own move hides it in the daily members.

**After the source.** The split is at the source's sample end, 2011-03-31. The Sharpe ratio is +2.02 before it and +1.27 after it, and the mean excess a period is +0.0016% before and +0.0005% after. The edge held after the source's date, at a third of its earlier size.

**What the label means here.** The label says the excess over bills is not luck. It doesn't say that the book is worth its capital. It earns 1.8% a year over bills while it ties up capital 2.3% of the time, and SPY bought and held earns more (the competitor warning). Its use is as the timing of an extra unit, as `pre-fomc-drift-overlay` tests on daily bars.

**The family.** This trial makes five in the `pre-fomc-drift` family, and the other four were rerun. `pre-fomc-drift-overlay` falls from paper trade to candidate: with five trials, StepM no longer rejects its alpha. Its write-up has a dated note. The other three keep their verdicts.

## What it did without

- **The paper's window.** The hourly grid starts at 09:30, so the window is 15:30 to 13:30, not 14:00 to 13:45. Minute bars, or intraday E-mini futures, would give the paper's window and its years from 1994 (under `wanted`).
- **The years from 1994 to 1999.** Alpha Vantage's hourly SPY starts in 2000, so 45 of the paper's 131 statements are not in the test.

## Literature issues opened

None. Lucca and Moench (2015), the one source, is reviewed in `docs/literature/pre-fomc-drift.md`.
