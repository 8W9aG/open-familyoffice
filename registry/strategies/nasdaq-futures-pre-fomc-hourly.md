# Nasdaq-100 futures in the day before each FOMC statement

## The claim

Nasdaq-100 futures rise in the day before each scheduled FOMC statement, as the S&P 500 does. So holding `NQ` from about 24 hours before each statement to two hours before it, and three-month Treasury bills at all other times, earns more than bills.

## The mechanism

Lucca and Moench (2015) find that the S&P 500 rose about 49 bp on average in the 24 hours before each scheduled FOMC statement from 1994 to 2011. Treasuries and money-market futures show no such drift, so the drift is in the price of equity risk, not in the level of rates. The paper finds it in E-mini S&P 500 futures from 1997 and in other major stock markets too. The Nasdaq-100 has a beta of about 1.16 to `SPY` (`docs/tickers/NQ.md`, section 4). If the drift is a fall in the price of equity risk before the decision's uncertainty resolves, then `NQ` must rise too, by about its beta times the drift in the S&P 500.

Who loses: the investors who sell equity risk, or hedge it, before the statement and buy it back after it.

A future trades nearly around the clock. So, unlike `SPY` on hourly bars, `NQ` can hold the overnight hours of the window on prices that trade, and its round trip is one future's spread, eight times a year.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. The intraday sample ends in March 2011 (`sample_end: 2011-03-31`), and the paper was published in 2015. The paper tests the S&P 500 and its E-mini future, not the Nasdaq-100, so a drift in `NQ` is a further claim that the paper does not make.
- The window copies `pre-fomc-drift-hourly`, which holds `SPY` in the same window on Alpha Vantage's hourly bars. I knew before this test that that unit has the verdict `paper trade`, and that `metals-pre-fomc` and `hyg-pre-fomc-hourly` were rejected. That knowledge chose the window. It did not choose the asset, which the draw (futures, hourly, with `NQ` among the suggested tickers) chose. No parameter is searched here.
- `docs/literature/pre-fomc-drift.md` reports that the close-to-close drift in `SPY` after 2011 was about 12 bp a statement, and close to that of any other day after 2016. So the drift may be gone in the test's window.

## What the dependency graph says

`docs/tickers/NQ.md` (`data_through: 2026-12-10`), section 4, says that the latest build has no usable edge into `NQ`. The draw's suggested edges go into `6E`, `MGC` and `HE`, not `NQ`, and they are daily or monthly. This rule uses no edge. It also takes no idea from the report, whose section 4 says nothing about FOMC days.

## The exact rule

- Ticker: `NQ`, Yahoo's continuous front-month series (`NQ=F`), on hourly bars. Yahoo keeps about 730 days of them, so the test covers about 16 statements.
- Horizon: hourly. Benchmark: cash (`DTB3`).
- Event dates: `macro-calendar`, `fomc.statement`, scheduled statements only, known from 1 January of each year.
- Parameters: `lead_hours: 24`, `cutoff_hours: 2`, as in `pre-fomc-drift-hourly`.
- In the market when the next scheduled statement is at most 24 hours ahead and more than 2 hours ahead: `before(24) and not before(2)`.
- Long only, all of the book in `NQ` when in the market, bills otherwise.

## The result expected, and what refutes it

Expected: at the drift after 2011, about 12 bp a statement in the S&P 500 and so about 14 bp in `NQ`, less a round trip of a few basis points. That is about 1% a year over bills before the bills' own return, in about 3% of the hours. With about 16 statements and a per-window volatility near 1%, the test can't tell that from zero. So the expected verdict is `rejected` or one for a short sample, whatever the sign.

Refuted if any of these holds:

1. The net return is not above bills, or the net Sharpe ratio is not above zero.
2. The deflated Sharpe ratio or the other checks of the harness fail.
3. The excess over bills after the source's date (2011-03-31) is not positive. All of the test's bars come after it.
