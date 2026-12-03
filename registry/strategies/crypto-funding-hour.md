# Bitcoin and ether in the hour after each perpetual-futures funding

Draw `draw-1203162103`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

## The claim

Bitcoin and ether earn more in the hour after each perpetual-futures funding time (00:00, 08:00 and 16:00 UTC) than in other hours. So holding BTC-USD and ETH-USD long only in those three hours earns a positive return after costs, with a Sharpe ratio above that of the two held long all day.

## The mechanism

The large crypto venues settle perpetual-futures funding every eight hours, at 00:00, 08:00 and 16:00 UTC. Funding has been positive most of the time: longs pay shorts. A long who closes just before the settlement and opens again just after it pays no funding for that period. If enough longs do this, they sell into the settlement and buy after it, so the price falls into the settlement and recovers in the hour after it. The rule takes the other side of their selling and holds through their buying. The ones who lose to it are the longs who pay a spread twice to avoid one funding payment, and the market makers who absorb their flow at the settlement.

Hansen, Kim and Kimbrough find spikes in volume and volatility at 00:00 and 16:00 UTC, and smaller ones at 08:00, on Binance and Coinbase, for bitcoin and ether. They relate them to the funding times. They report volume and volatility, not returns. So the return pattern in this thesis is this thesis's own claim, not the paper's.

## The sources

- Hansen, P. R., Kim, C. and Kimbrough, W. (2021). Periodicity in Cryptocurrency Volatility and Liquidity. arXiv:2109.12142. The sample ends on 31 May 2021. It was first posted on 24 September 2021.
- Baur, D. G., Cahill, D., Godfrey, K. and Liu, Z. F. (2019). Bitcoin time-of-day, day-of-week and month-of-year effects in returns and trading volume. *Finance Research Letters* 31, 78–92. Only its abstract was read: it finds time-of-day effects in returns that do not persist over time. This is the main reason to expect the claim to fail.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's hourly bars.
- Horizon: hourly.
- Score: the ticker's price, which is above zero, so every ticker is held when the gate is open (`side: long`, equal weights).
- Gate: act on the bars that start at 23:00, 07:00 and 15:00 UTC. The order fills at that bar's close, so the book holds the hour from 00:00 to 01:00, from 08:00 to 09:00 and from 16:00 to 17:00 UTC (`registry/README.md`, *When a rule acts*). Bills otherwise.
- Benchmark: the default, 1/N of the two held long.

## The result expected, and what refutes it

Expected: a mean return in the three held hours above the mean of all hours, before costs.

Refuted if the return before costs (the net total plus the costs) isn't above zero, or the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades three round trips a day. The coins' spreads come from the range estimator, which overstates them (#1175). So costs can decide it even if the thesis holds before costs. The return before costs is the test of the mechanism.
