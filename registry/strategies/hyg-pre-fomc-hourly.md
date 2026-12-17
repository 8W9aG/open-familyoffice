# High-yield bonds in the 24 hours before each FOMC statement

## The claim

High-yield bonds rise in the hours before each scheduled FOMC statement, as stocks do. So holding `HYG` from about 24 hours before each statement to two hours before it, and three-month Treasury bills at all other times, earns more than bills.

## The mechanism

Lucca and Moench (2015) find that the S&P 500 rose about 49 bp on average in the 24 hours before each scheduled FOMC statement from 1994 to 2011, and that Treasuries and money-market futures show no such drift. The drift is therefore in the price of risk, not in the level of interest rates. A high-yield bond is part a Treasury and part a short put on the firm, so its price carries an equity-like premium for default risk. If the pre-FOMC drift is a fall in that price of risk before the uncertainty about the decision resolves, then the credit part of `HYG` must rise too, in proportion to its equity beta. The Treasury part must show no drift, as the paper found.

Who loses: the investors who sell risk, or hedge it, before the statement and buy it back after it. That is the same counterparty as in the equity drift.

The equity beta of `HYG` is small. `docs/tickers/BAMLH0A0HYM2.md`, section 4, gives a beta of the high-yield spread on SPY of −4.54 bp of spread for each 1% of SPY. With a spread duration of about 4, that is about 0.18% of price for each 1% of SPY. So the drift in `HYG` is expected to be a small part of the drift in SPY: about 9 bp a window at the paper's 49 bp, and about 2 bp a window at the weaker drift after 2011 that `docs/literature/pre-fomc-drift.md` reports. The cost of a window is a round trip, which is 1 bp at `HYG`'s quoted spread since 2024 and more under the range estimate before 2024. So the claim can fail on costs alone.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. The intraday sample ends in March 2011 (`sample_end: 2011-03-31`), and the paper was published in 2015. The paper tests stocks, Treasuries and money-market futures, not corporate credit, so a drift in `HYG` is a further claim that the paper does not make.
- The window copies `pre-fomc-drift-hourly`, which holds SPY in the same 24-hour window on Alpha Vantage's hourly bars. I knew before this test that that unit has the verdict `paper trade`. That knowledge chose the window. It did not choose the asset, which the draw (bonds, hourly) chose. No parameter is searched here.

## What the dependency graph says

`HYG` has no ticker report. The draw's suggested edges into `HYG` (from `VWEHX` at a lag of 5 days, and from the UK three-month rate at a lag of 5 months, both in the graph as of 2020-01-01) are daily and monthly, and they say nothing about the hours before a statement. The report on the high-yield spread (`docs/tickers/BAMLH0A0HYM2.md`, section 4) finds no usable edge in the latest build. This rule uses no edge.

## The exact rule

- Ticker: `HYG`, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`), from 2007.
- Horizon: hourly. Benchmark: cash (`DTB3`).
- Event dates: `macro-calendar`, `fomc.statement`, scheduled statements only, known from 1 January of each year.
- Parameters: `lead_hours: 24`, `cutoff_hours: 2`.
- In the market when the next scheduled statement is at most 24 hours ahead and more than 2 hours ahead: `before(24) and not before(2)`. On a 14:00 statement that holds `HYG` from the 15:30 bar the day before to the close of the 12:30 bar on the day.
- Long only, all of the book in `HYG` when in the market, bills otherwise.

## The result expected, and what refutes it

Expected: a small positive excess over bills before costs, about 9 bp a window before 2011 and less after it, so a net return a little above bills, with a low drawdown because the book is in `HYG` for only about 3% of the hours.

Refuted if any of these holds:

1. The net return is not above bills, or the net Sharpe ratio is not above zero.
2. The deflated Sharpe ratio or the other checks of the harness fail.
3. The excess over bills after the source's date (2011-03-31) is not positive.
