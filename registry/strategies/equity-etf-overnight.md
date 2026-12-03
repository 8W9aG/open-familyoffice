# Small-cap and emerging-market ETFs held overnight only

Draw `draw-1203042645`: an explore draw (`strategies`, `equities`, `hourly`). The draw suggested `IWM` and `EEM`, which no hourly strategy uses yet. This thesis is committed before any test.

## The claim

Holding the iShares Russell 2000 ETF (`IWM`) and the iShares MSCI Emerging Markets ETF (`EEM`) only across the night, from the 16:00 close to the end of the first hourly bar at 10:30 New York time, and holding three-month bills for the rest of the US day, earns more than bills after costs and tax.

## The mechanism

Lou, Polk and Skouras (2019) find that the US market's return comes mostly overnight: for the CRSP value-weighted market, 0.55% a month overnight against 0.38% intraday, 1993 to 2013. They explain the split with clienteles: individuals and short-horizon traders buy at the open and push prices up then, and institutions trade during the day and against that. A holder who carries the night's risk, when the market is closed and positions can't be cut, earns a premium for it. The day's holders pay it.

`EEM` adds a second reason. Its underlying stocks trade in Asia and Europe while New York is closed. So its night return carries the news and the risk of whole markets that `EEM`'s holders bear with no way to trade. `IWM` adds a third: small stocks' opening auctions are the thinnest, and the paper's size effect sits intraday with an overnight part of the opposite sign. So `IWM` is the harder case, and it tests whether the premium is a market-wide one.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. Sample end: 2013 (US stocks, 1993 to 2013). Published: 2019. The paper reports gross returns only, and its own review warns that a twice-a-day round trip is sensitive to costs.
- Cliff, M., Cooper, M. J. and Gulen, H. (2008). Return differences between trading and non-trading hours: Like night and day. Its text could not be read (SSRN refused the fetch), so its dates are not used. A literature issue is opened for it.
- The repo's other overnight units, `index-futures-overnight` (ES, NQ) and `precious-metals-overnight-gld`, use the same clock rule.

## The exact rule

- Tickers: `IWM`, `EEM` (quoted spreads 1 bp and 2 bps).
- Horizon: `hourly`. Benchmark: `cash` (three-month bills).
- Parameters: `close_hour: 15.5`.
- Score: `price`. When: `clock(America/New_York) >= $close_hour`. The weight set on the 15:30 bar fills at the 16:00 close and holds over the next bar, which is the night and the 09:30–10:30 bar. The rule then holds bills from 10:30 to 16:00.
- Sizing: `weights: equal`, `side: long`.

Yahoo's first hourly bar runs from 09:30 to 10:30, so the hold includes the first hour of trading, which the paper counts as intraday. That is a proxy for close-to-open, not the paper's split.

## The result expected, and what refutes it

Expected: a positive gross return over bills, mostly from `EEM`. The daily round trip costs about 2 × (0.5 + 1) bps on `EEM` and 2 × 0.5 bps on `IWM` in spread, plus commission, about 250 round trips a year: roughly 3% to 5% a year. I expect the gross night premium on two years of data to be near that size, so the net result is close to zero and the verdict most likely rejected for lack of power.

Refuted if the mean excess return over bills after costs and tax is at or below zero, or if the night's share of each ETF's return in the sample is no larger than its share of hours. Not accepted unless the deflated Sharpe ratio passes 0.95.

