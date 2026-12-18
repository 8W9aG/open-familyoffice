# Equity ETFs follow their own closing half-hour of earlier days

Draw `draw-1218051925`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

## The claim

An equity ETF's return over the last half-hour of the session, 15:30 to 16:00 New York time, tends to repeat in that half-hour on later days. So for each of SPY, IWM, EEM, SMH, VNQ and SPYD, the sign of its compounded closing half-hour return over the last 20 trading days gives the sign of its closing half-hour return today. Holding each ETF long or short by that sign, in the last half-hour only, earns a positive return after costs.

## The mechanism

Index funds, ETF market makers and funds that rebalance to the close put their orders into the closing auction and the minutes before it. When such a trader works a large order over several days, it pushes the price the same way near the close on each day. A rule that follows the pattern is paid by those traders, as a liquidity provider who learns the pattern is paid. Heston, Korajczyk and Sadka find this periodicity in US stocks' half-hour returns at lags of whole days. They find it strongest in the first and the last half-hours, and the closing effect larger for S&P 500 members, which they link to index funds that trade at the close.

The difference from `commodity-etf-same-hour-periodicity` is cost. That unit traded every hour, so its sign flipped on half the bars, and the spreads took all its capital. This rule holds only the closing half-hour, the one where the source finds the largest effect. So it opens and closes one position a day in each ETF. Its cost is about one spread a day, near 1 bp for SPY and IWM and 2 bp for EEM and SPYD (`registry/tickers/`). SMH and VNQ have no quoted spread in the registry and pay the range estimate.

## The sources

- Heston, S. L., Korajczyk, R. A. and Sadka, R. (2010). Intraday patterns in the cross-section of stock returns. *Journal of Finance* 65(4), 1369–1407. Its sample is all NYSE common stocks from January 2001 to December 2005, so its sample end is 2005-12-31. It was published in 2010. Reviewed in `docs/literature/intraday-periodicity.md`. The daily strategy earns about 3 bp a half-hour before costs over the whole day, and over 8 bp in the closing half-hour (Table IV, as the review reports it). The review says the paper tests stocks only, and says nothing about whether ETFs show the pattern themselves. This test asks that question, in the half-hour where the effect is largest and the cost a day is smallest.
- `commodity-etf-same-hour-periodicity` (rejected) found no periodicity before costs in GLD or SLV, and a small one in USO, over all hours of the day. That is the only earlier test of the pattern on ETFs here.

## What the dependency graph says

The reports on IWM and SPYD (`docs/tickers/IWM.md`, `docs/tickers/SPYD.md`, section 4) say the latest build has no usable edge for either. The other four tickers have no report. The graph is built on daily and monthly series, and this rule reads only each ticker's own hourly bars, so the thesis uses no edge.

## The exact rule

- Tickers: SPY, IWM, EEM, SMH, VNQ and SPYD, every equity ETF with hourly bars in the registry. Their hourly bars come from Alpha Vantage's regular session, joined on Yahoo's grid (#1360): bars start at 09:30, 10:30 and so on to 15:30 New York time, which gives 7 bars a day. The last bar is the half-hour from 15:30 to 16:00.
- Horizon: hourly.
- Signal: `commodity-etf-same-hour-periodicity`'s score, with its parameters unchanged. At each bar, for each ETF, the product over k = 1 to 20 of the ETF's gross return over the bar that the position will hold, k trading days earlier, less 1 (`near: 5`, `far: 6`, `day: 7`, `one: 1`).
- Gate: the rule acts only at the 14:30 bar's decision, so it holds only the 15:30 to 16:00 bar (`entry_start: 14.5`, `entry_end: 15`, on the New York clock), as `bond-etf-intraday-momentum` does. At every other bar it holds bills.
- Sizing: `side: sign`, equal weights. Each ETF is held long when the score is above 0 and short when it is below, in equal shares.
- Benchmark: the default, 1/N of the six held long.
- An early close puts the 7-bar count out of step for the 20 days after it, and the gate then holds a bar of the next day's morning on the early-close day. This happens about three times a year, and it adds noise, not look-ahead.

Every parameter comes from the earlier units. This test fits none.

## The result expected, and what refutes it

Expected: a positive mean return before costs, in the order of 1 to 3 bp a day for each ETF, and a small positive mean excess over bills after costs. The book is in the market half an hour a day, so its return a year is small next to 1/N held long.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.
