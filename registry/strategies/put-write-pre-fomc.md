# Put-writing on the S&P 500 only into scheduled FOMC statements

Draw `draw-1224101233`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## The claim

Hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month) from the close on the eve of each scheduled FOMC statement to the close on the statement's day. Hold three-month Treasury bills at all other times. This earns more than bills after costs and UK tax.

## The mechanism

Two payments fall in the same day.

- **The drift.** The S&P 500 has risen in the hours before scheduled FOMC statements. A sold at-the-money put gains when the index rises.
- **The premium.** Before a scheduled statement, the holder of a put pays for insurance against a bad surprise. When the statement is out, that uncertainty is gone, and the put's implied volatility should fall. The seller of the put keeps the difference.

The other side is the investor who buys insurance into the statement, and pays more for it than the risk is worth on average. A seller who acts only on these days carries the risk of a crash on about 8 days a year, not on all of them.

The case against it has three parts. The drift is public since 2011, and it was weaker after that. A sold put gains less than the index in a large rise, and it loses almost as much in a large fall. The index sells its put on the third Friday, so on many statement days the put is no longer at the money, or has little premium left.

## The sources

- Lucca, D. O. and Moench, E. (2015). The Pre-FOMC Announcement Drift. *Journal of Finance* 70(1). Its review is `docs/literature/pre-fomc-drift.md`. The intraday sample ends in March 2011, and the journal version is of 2015. It tests stock indices, Treasuries and money-market futures, not option selling. Its main window ends before the statement. The close-to-close window here is the paper's own check, and it holds the reaction to the statement too.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003. It does not test days with announcements.

That implied volatility falls when a scheduled statement is out is this thesis's own step. No page in `docs/literature/` tests it.

**Hindsight.** I read the results of the same window on `SPY` before I wrote this. `pre-fomc-drift` has a net Sharpe ratio of +0.30 from 1994 to 2026, and is rejected. Its review measures a mean return on the statement's day of 12 bps from April 2011 to October 2026, with a t-statistic of 1.2, and of only 2 to 5 bps since 2016. `CBOE-PUT` moves with `SPY`, so this test is not independent of that one. The new part is the option premium.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: bills, which are the collateral of the put.
- Each day, read `fomc.ahead` from the macro calendar: the weekdays to the next scheduled statement, as known then. When it is 1, buy at that day's close and sell at the next close. Otherwise hold bills.
- Parameter: `lead: 1`, one day, the paper's close-to-close check. It is not tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: about 160 statements from 2007, a mean of 10 to 20 bps on each before costs, and a round trip of about 3 bps. That gives about 1% a year over bills, with a Sharpe ratio of 0.2 to 0.4. With so few events, the test has little power, and `rejected` is the likely label even if the edge is real.

Refuted if any of these is true:

- The mean return over bills, net of costs, is at or below 0.
- The mean return over bills on the statement days is at or below the mean on all other days that `CBOE-PUT` is held.
- The mean return over bills after March 2011, the end of the source's sample, is at or below 0.

One more figure tests the mechanism: `CBOE-PUT`'s return on the statement days less its beta times `SPY`'s return. If it is at or below 0, the option premium adds nothing to the drift.
