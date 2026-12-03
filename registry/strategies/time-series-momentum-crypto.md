# Time-series momentum in BTC and ETH, long or short, at a 40% volatility target

## What failed in `time-series-momentum`

The six-asset book (SPY, TLT, gold, crude oil, EURUSD and BTC-USD) was rejected. So were its eight revisions. The ETF, long-only, capped, slow-weight, futures and no-futures versions all had a Sharpe ratio near or under that of 1/N. Two problems came back each time:

- **The short leg lost money** in stocks, bonds and gold. Their bear markets are short and their drift is up, so a 12-month sign is short at the wrong time. Long-only revisions did a little better, but not better than 1/N.
- **The book could not take the paper's 40% volatility target.** SPY, TLT and EURUSD move 7% to 15% a year, so 40% needs two to five times leverage. The book holds a gross of 1, so it held a diluted version of the paper's rule.

Crypto was one asset in six, so these tests say little about it alone.

## The claim

Moskowitz, Ooi and Pedersen's 12-month time-series momentum, long or short, earns more for each unit of risk than holding BTC-USD and ETH-USD, when the book holds only these two coins.

## The mechanism

- **Long bear markets.** Crypto's bear markets last a year or more: 2014 to 2015, 2018, and 2022. Each fell by 75% to 85% from its peak. A 12-month return below zero is a sign that holds through most of such a fall, so the short leg earns in crypto where it lost in stocks and bonds.
- **Under-reaction and herding.** Moskowitz, Ooi and Pedersen explain the effect by slow reaction to news, then over-reaction. Crypto has no fundamentals that anchor a price, and retail buyers chase trends, so the effect should be larger here. Liu and Tsyvinski (2021) find strong time-series momentum in crypto at horizons of one to eight weeks.
- **The 40% target fits crypto without leverage.** BTC and ETH move 60% to 90% a year. So a 40% target scales the book down, never up, and the book holds the paper's rule as written.
- **Who loses.** Late buyers at the top of a cycle, and holders who sell late in a fall. The short side takes the other side of holders who do not sell during the fall.

## The sources

- **The main source:** Moskowitz, Ooi and Pedersen (2012), "Time series momentum", *Journal of Financial Economics* 104(2), pp. 228–250 ([docs/literature/time-series-momentum.md](../../docs/literature/time-series-momentum.md)). Its sample ends in 2009, and it was published in 2012. Crypto came after the sample, so all of this test is out of sample for the rule.
- Liu and Tsyvinski (2021), "Risks and returns of cryptocurrency", *Review of Financial Studies*. It finds time-series momentum in BTC at weekly horizons (#1158 reviews it).

## The rule

- **Tickers:** BTC-USD and ETH-USD, spot.
- **Each month,** at the first bar of the month, score each coin by its return over the last 365 daily bars (one year, since crypto trades every day).
- **Side:** long a coin whose score is above 0, short a coin whose score is below 0.
- **Weights:** inverse to each coin's volatility over the last 90 daily bars, to a gross of 1.
- **Volatility target:** scale the whole book down to 40% a year, measured on the same 90 bars, never up. The rest is in bills.
- **Parameters:** `lookback: 365`, `vol_window: 90`, `target_vol: 0.40`. The paper uses a 60-day centre of mass for its volatility. 90 bars is the window that `crypto-vol-managed` uses, so this test adds no new choice there.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's (about +1.0 from 2015 to 2026), with a much smaller drawdown than 1/N's 83%, and a positive return from the short leg in 2018 and 2022.
- **Refuted:** a Sharpe ratio at or below 1/N's, or a short leg that loses money over the whole test. The short leg loses money if crypto's falls reverse too fast for a 12-month signal.
