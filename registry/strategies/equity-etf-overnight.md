# Small-cap and emerging-market ETFs held overnight only

Draw `draw-1203042645`: an explore draw (`strategies`, `equities`, `hourly`). The draw suggested `IWM` and `EEM`, which no hourly strategy uses yet. This thesis is committed before any test.

## In brief

- **Claim:** A holder of IWM and EEM across the night earns a premium, so it beats bills after costs and tax.
- **Rule:** Hold IWM and EEM in equal shares from the 16:00 close to 10:30 New York time, else bills.
- **Result:** Sharpe -3.09 and -43.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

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

## The result

The test: `scripts/backtest.py equity-etf-overnight`, on Yahoo's hourly `IWM` and `EEM` bars from 2024-01-05 to 2026-12-02 (5,070 periods), with idle cash at the three-month bill rate, the quoted spreads and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.742 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over bills after costs and tax is +0.000007 a period, which passes, but only just.

| Metric | Strategy, net | Bills (the benchmark) |
| --- | --- | --- |
| Total | +15.0% | +13.4% |
| A year | +4.9% | +4.4% |
| Volatility | 15.8% | 0.3% |
| Sharpe ratio | +0.11 | — |
| Max drawdown | −19.1% | 0.0% |

- **The night carries the return, as the thesis said.** Over Yahoo's last 728 days, the 16:00-to-10:30 bar holds about 81% of `IWM`'s log price return (+28.5% against +6.7% for the other six bars of the day) and about 57% of `EEM`'s (+23.8% against +17.6%), in one bar of seven. Those are price returns, so each ex-dividend drop falls in the night and lowers its share. Each ETF's mean night is about 3 to 4 bps, with a t-statistic near 1 (1.00 for `IWM`, 0.73 for `EEM`). So the second test of the refutation passes, but on a sample too short to tell the effect from noise.
- **Costs take most of it.** The round trip each day costs 21% of starting capital over the sample, 55% of the Sharpe ratio before costs, over Carver's limit of a third (`trading speed`). The gross night premium of about 3.5 bps a day is close to the cost of the round trip, as expected.
- **The competitor.** `SPY` bought and held beats it, by 0.000069 a period. The rule holds the ETFs 14% of the time, so it gives up the day's return as well as the market's drift.
- **After the source.** Every period is after the paper's sample end, 2013. The harness's check gives a Sharpe ratio of +0.38 there, and a mean excess of +0.001% a period: positive but small.
- **The thesis held in part.** The night's premium is there, in both ETFs, as Lou, Polk and Skouras report for the market. It is not large enough to pay for trading in and out every day, and two years can't establish it.

## What it had to do without

- **Close-to-open.** Yahoo's first hourly bar ends at 10:30, so the hold includes the first hour of trading, which the paper counts as intraday. With the open price, the rule could exit at 09:30.
- **A long sample.** Yahoo keeps about two years of hourly bars, and none of the crisis windows.
- **Execution at the auctions.** The cost model charges half the quoted spread a fill. The closing and opening auctions can fill at one price with no spread, which would cut most of the cost. The harness has no auction model.

## Literature issues

- #1576: Cliff, Cooper and Gulen (2008), *Return differences between trading and non-trading hours: Like night and day*. SSRN refused the fetch.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −3.09 to −3.07, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
