# Nasdaq-100 futures in the day before each FOMC statement

## In brief

- **Claim:** Nasdaq-100 futures rise in the day before each scheduled FOMC statement, as the S&P 500 does.
- **Rule:** Hold `NQ` from 24 hours before each scheduled FOMC statement to 2 hours before it, else bills.
- **Result:** +4.9% a year against bills' +4.2% from 2024 to 2026, Sharpe +0.26, with a drawdown of 2.1%; rejected.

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

## The test and the result

The harness ran the spec with `scripts/backtest.py nasdaq-futures-pre-fomc-hourly` on 13,994 hourly bars from 2024-07-12 to 2026-12-18. The record is `backtests/nasdaq-futures-pre-fomc-hourly.json`. The rule held `NQ` in 20 windows of 21 bars, which is 3.0% of the bars. Each window started with the bar from 15:00 New York time on the day before the statement and ended with the close of the 12:00 bar on its day, one hour before the 14:00 statement.

| Metric | `nasdaq-futures-pre-fomc-hourly`, net | Bills (`DTB3`) |
| --- | --- | --- |
| Total return | +12.2% | +10.6% |
| Return a year | +4.9% | +4.2% |
| Volatility | 2.8% | 0.2% |
| Sharpe ratio | +0.26 | — |
| Largest drawdown | 2.1% | 0.0% |

The verdict is `rejected`. The deflated Sharpe ratio is 0.657, under the level of 0.95, and StepM does not reject a zero alpha. The checks of the look-ahead oracle, the excess after costs and tax, the drawdown and the exposure pass.

**Each window.** From the record's series, the mean excess over bills in a window was +12.3 bp before the exit's cost, with a standard deviation of 81 bp, so the t-statistic is 0.67. Twelve of the 20 windows were above bills. The exit bars carry about 90 bp of costs in all, about 4.5 bp a window, so the net excess was about +8 bp a window. The best window (30 July 2024, +251 bp) and the worst (28 July 2026, −138 bp) are each larger than the sum of the other 18. The in-market Sharpe ratio is above that of a random hold of the same exposure in only 55% of draws (null p 0.45).

**The thesis.** The sign is as the thesis expected, and the size, about 12 bp a window before costs, is close to the drift after 2011 that `docs/literature/pre-fomc-drift.md` reports for `SPY`. But 20 windows can't tell that from zero, as the thesis said before the test. So the claim is not shown. Refutation 1 does not hold: the net return is above bills and the net Sharpe ratio is above zero. Refutation 2 holds: the deflated Sharpe ratio and StepM fail.

**After the source.** All of the test's bars come after the paper's sample end (2011-03-31). The mean excess over bills after it is positive, so refutation 3 does not hold. The check has no bars before the date to compare with.

## What the unit had to do without

- **A long sample.** Yahoo keeps about 730 days of hourly bars, so the test covers 20 statements, not the paper's 131. `pre-fomc-drift-hourly` on `SPY` covers statements from 2000 on Alpha Vantage's bars. No free source has long hourly bars of CME futures.
- **A quoted spread.** `NQ` has no `spread` in the registry, so the harness charges a spread estimated from the bars' range (`docs/tickers/NQ.md`, section 3). A quoted spread of about a quarter of a point would cost much less than 4.5 bp a round trip.
- **The paper's exact window.** The paper holds from 14:00 on the day before to 13:45 on the day. Hourly bars give 15:00 to 13:00.
- **Single contracts.** Yahoo's front-month series rolls on the provider's day. The harness back-adjusts the roll by ratio, and no window here holds across a roll.

## Literature issues

None. The only source, Lucca and Moench (2015), is reviewed in `docs/literature/pre-fomc-drift.md`.
