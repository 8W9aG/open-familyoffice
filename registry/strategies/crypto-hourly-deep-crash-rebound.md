# Crypto: buy the day after an hourly crash of 5% or more

Draw `draw-1212170408`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-hourly-shock-rebound`, so it is a new trial in that family. This thesis was written before any test.

## The claim

After an hour in which a coin falls by 5% or more, and also by more than 4 standard deviations of its last 720 hourly returns, the coin recovers more than the cost of a round trip over the next day. So hold BTC-USD and ETH-USD long, in equal shares, for the 24 hours after such a crash in that coin, and hold bills otherwise. This rule earns more a unit of risk, after costs, than holding the two coins.

## What failed in the unit that this revises

`crypto-hourly-shock-rebound` held a coin for 24 hours after any hour with a z-score below −4. It was rejected: a Sharpe ratio of −0.68 against 1/N's +0.84, and a drawdown of 100%. Its write-up found a rebound before costs. After a crash hour, ETH-USD rose by 1.45% on average over the next 24 hours, and BTC-USD by 0.58%. But the costs took about 1% each time the book turned over, and the book turned over about 950 times.

That write-up put most of the cost on the range-based spread estimate. This unit reads the cost model again. `BTC-USD` and `ETH-USD` pay `coinbase-advanced-us` fees: a taker fee of 0.9% of each fill, at the Intro tier (`open_familyoffice/costs.py`). The spread estimate is monthly and lagged by a month (`open_familyoffice/spreads.py`), so it isn't widest in the crash hour itself. So a round trip of the full book costs about 1.8% in fees alone, and the spread adds to that. The mean rebound of both coins is below that cost.

A z-score of −4 is a small move in a calm month. When the last 720 hours had a standard deviation of 0.4%, a fall of 1.6% is a crash. A rebound from a fall of 1.6% can't pay a cost of 1.8%. So the revision keeps the z-score and adds a floor on the size of the fall: the hour's return must also be below −5%. A fall of 5% is almost three times the round trip's fees. If the rebound is a fixed part of the fall, it pays for itself only after large falls. The floor also makes the trades fewer, so the book turns over less.

## The mechanism

A crash in one hour is mostly forced selling: leveraged longs liquidated on perpetual-swap venues, and stop-loss orders that fire one after another. These sellers don't choose the price. The larger the fall, the more of it is forced, and the larger the gap between the price and what the holders who stay think the coin is worth. When the liquidations stop, the price recovers part of the fall. The traders who lose to the rule are the forced sellers and the late sellers who sell in panic in the hours after.

## The sources

- Miralles-Quirós, J. L. and Miralles-Quirós, M. M. (2022), Intraday Bitcoin price shocks: when bad news is good news. *Journal of Applied Economics* 25(1), 1294–1313. As the predecessor's thesis records, its abstract finds "clear evidence of overreaction after negative shocks", largest "between 6 and 24 hours after the event", after "hourly price shocks defined by filter sizes". Its full text wasn't read (#1790), so its filter sizes and sample dates are not known here. It gives no sample end. RePEc gives its publication as December 2022, and the spec uses the year, 2022, as the predecessor's does.
- The predecessor's own write-up, `registry/strategies/crypto-hourly-shock-rebound.md`, for the rebound before costs and the count of trades. This unit's floor of 5% was chosen from the cost model, not from a test of returns after falls of each size.

## What the dependency graph says

No ticker report covers BTC-USD or ETH-USD (`docs/tickers/`), and the graph's members (`registry/graphs/all.json`) are daily series that don't include Coinbase's hourly bars. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, with hourly bars from Coinbase Exchange.
- Horizon: hourly. The rule acts on each hourly bar.
- Crash hour: `ratio(return(price, 1), volatility(price, 720)) < −4 and return(price, 1) < −0.05`. The first part is the predecessor's signal, unchanged.
- Hold: a coin is held long while any of its last 24 hours was a crash hour: `mean(crash, 24) > 0`.
- Sizing: `side: long`, equal shares among the coins held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.
- Parameters: `one: 1`, `window: 720`, `entry_low: −4`, `drop: −0.05`, `hold: 24`, `none: 0`. Only `drop` is new. It was set from the fee before the test, and it wasn't tuned.

## The result expected, and what refutes it

Expected: the book is in a coin in far fewer hours than the predecessor's 11.9%, and turns over far less than its 950 times. Its mean return after costs in the hours that it holds a coin is above the bill rate. Its Sharpe ratio after costs is above the 1/N buy-and-hold's, with a far smaller drawdown.

Refuted if the mean return after costs in the hours that it holds a coin is at or below the bill rate, or if its deflated Sharpe ratio, counted over both trials of the family, is below the harness's level. The book is out of the market most of the time, so it can earn less in total than the coins. That alone doesn't refute the rebound, but it fails the harness's test against the benchmark.

The main risk is that falls of 5% in an hour are too rare after the early years. Then most of the record comes from 2015 to 2018, when the coins were small, and the span after the source has too few trades to judge.
