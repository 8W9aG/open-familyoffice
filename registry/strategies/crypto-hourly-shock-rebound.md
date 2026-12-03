# Crypto: buy the day after an hourly crash

Draw `draw-1203195541`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

## The claim

After an hour in which a coin falls far more than usual, the coin recovers part of the fall over the next day. So hold BTC-USD and ETH-USD long, in equal shares, for the 24 hours after an hourly crash in that coin, and hold bills otherwise. This rule earns more a unit of risk, after costs, than holding the two coins.

## The mechanism

A crash in one hour is mostly forced selling: leveraged longs liquidated on perpetual-swap venues, and stop-loss orders that fire one after another. These sellers don't choose the price. Their sales push it below what the holders who stay think it is worth. When the liquidations stop, the price recovers part of the fall. The traders who lose to the rule are the forced sellers and the late sellers who sell in panic in the hours after. The rule supplies liquidity and is paid for taking the risk in the worst hours.

The daily version of this idea, `crypto-abnormal-fall-rebound-week`, was rejected: after a bad day there was no rebound over a week. This unit tests a different claim. The shock is one hour, not one day, and the hold is the day after it, which is the horizon at which the source finds the overreaction.

## The sources

- Miralles-Quirós, J. L. and Miralles-Quirós, M. M. Intraday Bitcoin price shocks: when bad news is good news. *Journal of Applied Economics* 25(1), 1294–1313. <https://doi.org/10.1080/15140326.2022.2151253>. Its abstract, as RePEc shows it, says that the paper analyses "over- and under- reaction effects on Bitcoin after hourly price shocks defined by filter sizes", that "our results show clear evidence of overreaction after negative shocks", that these overreactions are largest "between 6 and 24 hours after the event", and that "investors would be able to develop a profitable trading strategy simply by focusing on investing after negative shocks". The publisher's page and DOAJ refused this run (403), so its full text wasn't read. Its filter sizes, data source and sample dates are not known here. RePEc gives its publication as December 2022, and a search result gave it as published online on 2022-12-28. The spec uses only the year, 2022, which the README reads as its 31 December. It gives no sample end.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, with hourly bars from Coinbase Exchange.
- Horizon: hourly. The rule acts on each hourly bar.
- Signal: `z = zscore(return(price, 1), 720)`, the hour's return as a z-score over the last 720 hourly returns (30 days of a market that is open all day). An hour is a crash when `z < −4`. The paper's filter sizes aren't known here, so the threshold of −4 is this unit's own, chosen before the test so that a crash is rare.
- Hold: a coin is held long while any of its last 24 hours was a crash: `mean(z < −4, 24) > 0`. The 24 hours are the end of the source's 6 to 24 hours.
- Sizing: `side: long`, equal shares among the coins held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.
- Parameters: `one: 1`, `window: 720`, `entry_low: −4`, `hold: 24`, `none: 0`. None were tuned.

## The result expected, and what refutes it

Expected: a positive mean return after costs in the hours that it holds a coin, and a Sharpe ratio after costs above the 1/N buy-and-hold's, with the book in a coin in only a few percent of hours and a far smaller drawdown than the coins'.

Refuted if its mean return after costs in the hours that it holds a coin is at or below the bill rate, or if its deflated Sharpe ratio is below the harness's level. The rule is out of the market most of the time, so it can earn less in total than the coins. That alone doesn't refute the rebound, but it fails the harness's test against the benchmark.

The main risk is cost. The rule buys in the most volatile hours, when the harness's range-based spread estimate (#1175) is widest.
