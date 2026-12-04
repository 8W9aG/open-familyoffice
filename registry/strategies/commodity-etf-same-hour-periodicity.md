# Commodity ETFs follow their own return at the same hour on earlier days

Draw `draw-1204015828`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## The claim

An ETF's return over one hour of the trading day tends to repeat at that same hour on later days. So for each of GLD, SLV and USO, the sign of its compounded return over the same hourly bar on each of the last 20 trading days gives the sign of its return over that bar today. Holding each ETF long or short by that sign, every hour, earns a positive return before costs. The test is whether anything is left after the ETFs' spreads.

## The mechanism

Some large traders work their orders at the same time each day: funds that trade at the open or near the close, dealers who hedge at a fixed hour, and in commodities the daily settlement windows and the London fixes. When such a trader works an order over several days, it pushes the price the same way at the same hour on each day. A rule that follows the pattern is paid by those traders, as liquidity providers who learn the pattern are paid. Heston, Korajczyk and Sadka find this periodicity in US stocks' half-hour returns at lags of whole days.

The risk to the claim is cost. A sign that can change from one hour to the next makes the book trade several times a day, and each trade pays half the ETF's spread.

## The sources

- Heston, S. L., Korajczyk, R. A. and Sadka, R. (2010). Intraday patterns in the cross-section of stock returns. *Journal of Finance* 65(4), 1369–1407; the working paper is arXiv:1005.3535. Its sample is all NYSE-listed firms "from January 2001 through December 2005", in half-hour returns, so its sample end is 2005-12-31. It was published in 2010. It finds "a striking pattern of return continuation at half-hour intervals that are exact multiples of a trading day", which "lasts for at least 40 trading days". The decile spread on days 2 to 5 is "roughly one basis point per half-hour": small next to an ETF's spread. Its sample is stocks, not commodity funds, so this test asks whether the pattern carries over. Reviewed in `docs/literature/intraday-periodicity.md`, which builds no standalone strategy: the authors' decile strategies earn about 3 bp a half-hour before costs, and lose after the quoted spreads of 2001 to 2005 stocks. GLD, SLV and USO quote far narrower spreads (GLD 1 bp, SLV 2 bp), so the cost that killed the stock strategy is smaller here. That is the reason to test it.

## The exact rule

- Tickers: GLD, SLV and USO. Their hourly bars come from Alpha Vantage's regular session, joined on Yahoo's grid (#1360): bars start at 09:30, 10:30 and so on to 15:30 New York time, which gives 7 bars a day.
- Horizon: hourly.
- Signal: at each bar, for each ETF, the product over k = 1 to 20 of the ETF's gross return over the bar that the position will hold, k trading days earlier, less 1. The rule acts at the start of a bar, reads the bars closed by then, fills at that bar's close and holds the next bar. So the held bar's return one day earlier is the bar from offset 6 to offset 5 (`near: 5`, `far: 6`), and each earlier day is a further `day: 7` bars back. The product is built as `g · lag(g · lag(g · …, day), day)`, so that one parameter reaches all 20 days.
- Sizing: `side: sign`, equal weights. Each ETF is held long when the score is above 0 and short when it is below, in equal shares.
- Benchmark: the default, 1/N of the three held long.
- An early close puts the 7-bar count out of step for the 20 days after it. This happens about three times a year, and it adds noise, not look-ahead.

The number of days, 20, was set before any test and is not tuned.

## The result expected, and what refutes it

Expected: a positive mean return before costs. After the spreads, the mean return may be near zero.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.
