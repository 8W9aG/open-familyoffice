# Time-series momentum in BTC and ETH, long or short, at a 40% volatility target

## In brief

- **Claim:** Twelve-month time-series momentum works in BTC and ETH, long or short, because crypto's bear markets last long enough for the short leg to earn.
- **Rule:** Each month, hold each of BTC-USD and ETH-USD long if its 365-day return is positive, else short, weighted by inverse volatility and scaled down to 40% a year.
- **Result:** Sharpe +0.42 against 1/N's +1.01 from 2015 to 2026, with a drawdown of 89% against 89%; rejected.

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

## The test

`uv run python scripts/backtest.py time-series-momentum-crypto`, from 2015-10-02 to 2026-12-03 (4,081 daily periods), at Coinbase Advanced's fees and Yahoo's range-estimated spreads. The family now has ten trials, and each member's record was rerun to count them. Every member stays rejected.

## The result

**Rejected.** The book made +11.3% a year with a Sharpe ratio of +0.42, against 1/N's +58.0% a year and +1.01. Its drawdown was 89%, from 2017-12-16 to 2020-09-23, against 1/N's 89%. Its deflated Sharpe ratio is 0.42 over ten trials, against the level of 0.95. Costs took 39% of its Sharpe ratio before costs.

Each calendar year, against the benchmark:

| Year | This book | Benchmark |
| --- | --- | --- |
| 2015 (from October) | −48% | +79% |
| 2016 | +115% | +124% |
| 2017 | +435% | +1,369% |
| 2018 | −3% | −74% |
| 2019 | −62% | +92% |
| 2020 | −19% | +303% |
| 2021 | +94% | +60% |
| 2022 | +36% | −64% |
| 2023 | −31% | +155% |
| 2024 | +78% | +121% |
| 2025 | −51% | −6% |
| 2026 (to 3 December) | +17% | −32% |

**The thesis did not hold.** The short leg earned in the bear markets, as expected: the book lost 3% in 2018 and made 36% in 2022, when the coins fell by 64% to 74%. But crypto's recoveries are fast and large, and a 12-month return stays below zero for months after the low. So the book was short at the start of each recovery: late 2015, 2019, early 2020 and 2023. It lost 62% in 2019 alone. Those losses are larger than the gains in the falls. The long leg also lagged, because the volatility target held about half the book in bills in the strongest rallies, such as 2017.

The 40% target did not hold the book's volatility near 40%. It measured 51%, because the scale uses the last 90 days, and a reversal raises volatility after the book is sized.

**After the source.** All 4,081 periods are after Moskowitz, Ooi and Pedersen's sample end (2009-12-31). The Sharpe ratio there is +0.47, against the benchmark's +1.08. So the edge did not hold after the source, in this market.

## What the unit did without

- **A real short.** Coinbase's US spot market does not lend coins. The harness charges a spot short its default borrow fee of 0.20% a year. A real book would short a perpetual future and pay or earn its funding rate. Shorts mostly earn funding in bull markets, which is when this book's shorts lost, so funding would make the result a little better, not change the verdict. The YAML asks for a funding-rate dataset under `wanted`.
- **Two coins.** BTC and ETH are survivors, and two assets give the book little diversification. The paper's Sharpe ratio comes from 58 contracts in four asset classes.
- **Range-estimated spreads.** Yahoo has no quoted spreads for the coins (#1175).
- **The paper's volatility estimate.** The paper uses an exponentially weighted variance with a 60-day centre of mass. The grammar has a simple 90-bar window.

## Literature

No new issues. `docs/literature/time-series-momentum.md` reviews Moskowitz, Ooi and Pedersen (2012), and #1158 reviews Liu and Tsyvinski (2021).

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2016-08-02, not 2015-10-02. The Sharpe ratio went from +0.42 to +0.53. The verdict doesn't change: rejected.
