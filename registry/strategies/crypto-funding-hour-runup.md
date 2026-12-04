# Bitcoin and ether in the hour after each funding time, after a run-up

Draw `draw-1204062443`: a revise draw for an hourly strategy in the crypto market, of `crypto-funding-hour`. This thesis was written before any test.

## The claim

The hour after a perpetual-futures funding time (00:00, 08:00 and 16:00 UTC) pays a premium only when longs paid a high funding rate at that settlement. A coin that rose over the last three days stands in for a high funding rate. So holding BTC-USD or ETH-USD long in the hour after each funding time, only when that coin rose more than 5% over the 72 hours before, earns a positive return before costs. Its Sharpe ratio is above that of `crypto-funding-hour`, which held that hour after every settlement.

## What failed in the unit that this revises

`crypto-funding-hour` held both coins in the hour after every settlement. It was rejected: its return before costs wasn't positive, so the hours after the funding times paid no premium. Its write-up named the missing piece: the mechanism needs positive funding, when longs pay, and the rule held whatever the funding rate was. A funding-rate history isn't registered. This revision uses a proxy for it, and changes nothing else.

## The mechanism

Funding is set from the perpetual's premium over spot. Schmeling, Schrimpf and Todorov find that crypto carry, the futures' premium over spot, comes mainly from "trend-chasing and attention by smaller investors seeking leveraged upside exposure to crypto assets in boom periods". So after a run-up, leveraged longs crowd in, the premium widens, and funding is high. That is when a long gains the most from closing just before a settlement and opening again just after it. If enough longs do this, they sell into the settlement and buy back in the hour after it. The rule holds through their buying. The ones who lose to it are the longs who pay the spread twice to skip one high funding payment.

## The sources

- Hansen, P. R., Kim, C. and Kimbrough, W. (2021). Periodicity in Cryptocurrency Volatility and Liquidity. arXiv:2109.12142. The main source, for the funding times and the spikes in volume and volatility at them. The sample ends on 31 May 2021. It was first posted on 24 September 2021. It reports volume and volatility, not returns.
- Schmeling, M., Schrimpf, A. and Todorov, K. (2023). Crypto carry. BIS Working Paper 1087. Published on 4 April 2023. For the link between trend-chasing in boom periods and a high premium of futures over spot. Its sample end could not be read, so it gives none here.
- Baur, Cahill, Godfrey and Liu (2019), as in `crypto-funding-hour`: time-of-day effects in bitcoin's returns that do not persist. The main reason to expect the claim to fail again.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's hourly bars. Family: `crypto-funding-hour`.
- Gate, for each coin on its own: act on the bars that start at 23:00, 07:00 and 15:00 UTC, as `crypto-funding-hour` does, so the book holds the hour from 00:00 to 01:00, from 08:00 to 09:00 and from 16:00 to 17:00 UTC. And the coin's return over its last 72 hourly bars is above 5% (`return(price, 72) > 0.05`).
- Sizing: equal weights, long only. A coin that passes the gate holds half the book. The rest is in bills.
- Benchmark: the default, 1/N of the two held long.
- Source split: Hansen, Kim and Kimbrough's sample end, 2021-05-31, as in the unit that this revises.

## The result expected, and what refutes it

Expected: a mean return in the held hours above zero before costs, and above the mean return before costs of `crypto-funding-hour`.

Refuted if the return before costs (the net total plus the costs) isn't above zero, or the mean return after costs is at or below zero, or the deflated Sharpe ratio, over the family's trials, is below the harness's level. The gate holds less often than the parent did, so the costs are smaller, but the coins' spreads are still range-estimated and overstated (#1175). The return before costs is the test of the mechanism.
