# Bitcoin and ether in the four hours after each funding time, after a run-up

Draw `draw-1212193243`: a revise draw for an hourly strategy in the crypto market, of `crypto-funding-hour-runup`. This thesis was written before any test. The family is `crypto-funding-hour`, and this unit is its third trial.

## The claim

After a run-up, the buying back that follows a perpetual-futures funding time (00:00, 08:00 and 16:00 UTC) goes on for more than one hour. So holding BTC-USD or ETH-USD long in the four hours after each funding time, only when that coin rose more than 5% over the 72 hours before, earns a positive return after costs. Its Sharpe ratio is above that of `crypto-funding-hour-runup`, which held only the first hour.

## What failed in the unit that this revises

`crypto-funding-hour-runup` was rejected, with a Sharpe ratio of -8.12. Its write-up found two causes:

1. **Costs.** Each held hour was one round trip. A range-estimated spread on an hourly bar is far larger than the hour's mean return (#1175), so the costs took more than the whole gross return.
2. **No gross edge after the source's date.** Its held hours earned about 2 bp (BTC-USD) and 11 bp (ETH-USD) before costs over the whole sample. All of that came before June 2021, and it was not significant there. From June 2021, neither coin earned anything in the held hour.

This revision addresses the first cause: it holds four hours for each round trip, in place of one. So each spread paid buys four times the exposure. It changes nothing else: the same coins, the same funding times, the same 72-hour run-up of 5%. The second cause is a reason to expect the claim to fail again. If the buying back after a settlement is spread over several hours, a one-hour window saw only part of it. Then the four-hour window shows a gross return after June 2021 that the one-hour window missed. If it does not, the mechanism is not there.

## The mechanism

As in `crypto-funding-hour-runup`. After a run-up, leveraged longs crowd into the perpetuals, the premium over spot widens, and funding is high. Schmeling, Schrimpf and Todorov link crypto carry to "trend-chasing and attention by smaller investors seeking leveraged upside exposure to crypto assets in boom periods". A long gains the most from closing before a settlement and opening again after it when funding is high. If enough longs do this, they sell into the settlement and buy back after it. Not every long reopens at once: some wait for a better price, and some reopen on a later signal. So the buying back can last for more than one hour. The ones who lose to it are the longs who pay the spread twice to skip one funding payment.

## The sources

- Hansen, P. R., Kim, C. and Kimbrough, W. (2021). Periodicity in Cryptocurrency Volatility and Liquidity. arXiv:2109.12142. The main source, for the funding times and the spikes in volume and volatility at them. The sample ends on 31 May 2021. It was first posted on 24 September 2021. It reports volume and volatility, not returns. It is issue #1729.
- Schmeling, M., Schrimpf, A. and Todorov, K. (2023). Crypto carry. BIS Working Paper 1087, published on 4 April 2023. For the link between boom periods and a high premium of futures over spot. Its sample end could not be read, so it gives none here. It is issue #1916.
- Baur, Cahill, Godfrey and Liu (2019): time-of-day effects in bitcoin's returns that do not persist (issue #1730). A reason to expect the claim to fail.
- Heston, Korajczyk and Sadka (2010), `docs/literature/intraday-periodicity.md`. Intraday patterns in stock returns that are real before costs but that no strategy profits from after the spread. The same risk applies here.

No web search was done: this is an unattended run (#1528).

## What the dependency graph says

Neither BTC-USD nor ETH-USD has a ticker report in `docs/tickers/`. The graph (`registry/graphs/all.json`) is built on daily series from Yahoo Finance and FRED, and `registry/graphs/suggested-edges.json` names neither coin. The rule is about hours of the day, which a daily graph can't see. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's hourly bars. Family: `crypto-funding-hour`.
- Gate, for each coin on its own: act on the bars that start at 23:00 to 02:00, 07:00 to 10:00 and 15:00 to 18:00 UTC. So the book holds 00:00 to 04:00, 08:00 to 12:00 and 16:00 to 20:00 UTC (`clock` reads the start of the bar that the rule acts on, and the position is held through the next bar). And the coin's return over its last 72 hourly bars is above 5% (`return(price, 72) > 0.05`), read at each bar, as in the unit that this revises.
- Sizing: equal weights, long only. A coin that passes the gate holds half the book. The rest is in bills.
- Benchmark: the default, 1/N of the two held long.
- Source split: Hansen, Kim and Kimbrough's sample end, 2021-05-31.

## The result expected, and what refutes it

Expected: a mean return after costs above zero, a Sharpe ratio above `crypto-funding-hour-runup`'s -8.12, and a gross mean return of the held hours above zero after 2021-06-01.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio over the family's three trials is below the harness's level, or the gross mean of the held hours after 2021-06-01 is not above zero. The last is the test of the mechanism, because the range-estimated spreads overstate the costs (#1175).
