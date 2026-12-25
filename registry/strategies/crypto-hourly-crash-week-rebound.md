# Crypto: hold for a week after an hourly crash of 5% or more

Draw `draw-1225135313`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-hourly-deep-crash-rebound`, so it is a new trial in the family of `crypto-hourly-shock-rebound`, its fourth. This thesis was written before any test.

## The claim

After an hour in which a coin falls by 5% or more, and also by more than 4 standard deviations of its last 720 hourly returns, the coin keeps recovering for a week, not only for a day. So hold BTC-USD and ETH-USD long, in equal shares, for the 168 hours after such a crash in that coin, and hold bills otherwise. One round trip then pays for up to seven days of recovery. This rule earns more a unit of risk, after costs, than holding the two coins.

## What failed in the unit that this revises

`crypto-hourly-deep-crash-rebound` held a coin for 24 hours after the same crash hour. It was rejected. Its write-up says that the return before fees was about 1.9% over a 24-hour hold, and that a round trip pays about 1.8% in fees at Coinbase's Intro tier. So the fees took the rebound.

The fee is paid for each trade, not for each hour held. A rule can beat it in three ways:

- **Pay a lower fee.** That needs a trader with more volume, so it isn't a change to the rule.
- **Choose crashes with a larger rebound.** `crypto-hourly-uptrend-crash-rebound` tried that, with a 90-day trend. It was rejected too. Its net return in the hours held was below that of 1/N in the same hours.
- **Hold each trade for longer.** No member of the family has tried it. This revision does so, and changes nothing else.

## The mechanism

A crash of 5% in one hour is mostly forced selling: leveraged longs liquidated on perpetual-swap venues, and stop-loss orders that fire one after another. The price recovers when buyers with capital take the coins. The first part of that is fast, and the predecessor held it. The rest should be slow. The traders who were liquidated have lost their margin, market makers have cut their risk, and money from outside takes days to come in. Until it does, a holder of the coin is paid for the risk that others can't carry. The traders who lose to the rule are the forced sellers, and those who wait for calm before they buy back.

There is a plain reason for doubt. A coin's mean return over any week was large in this sample. So a longer hold earns more of the coins' own drift, with no rebound at all. The test must therefore compare the rule with 1/N in the same hours, and with random books of the same exposure.

## The sources

- Miralles-Quirós, J. L. and Miralles-Quirós, M. M. (2022), Intraday Bitcoin price shocks: when bad news is good news. *Journal of Applied Economics* 25(1), 1294–1313. As the first unit's thesis records, its abstract finds "clear evidence of overreaction after negative shocks", largest "between 6 and 24 hours after the event". That speaks for the crash signal, and against a longer hold: it puts the largest effect inside the first day. Its full text wasn't read (#1790). It gives no sample end. The spec uses the publication year, 2022, as the other members do.
- Lehmann (1988), `docs/literature/weekly-reversal-lehmann.md`: stocks that fell most in one week rose in the next. It covers US stocks from 1962 to 1986, sorted against each other, not coins after a crash. It gives the week as a plain horizon for a reversal, and this rule doesn't rest on its numbers.
- The family's own write-ups, for the return before fees. The week was chosen from them and from the fee, so it carries hindsight on the first day's rebound. No return after hour 24 was looked at before this thesis.

## What the dependency graph says

No ticker report covers BTC-USD or ETH-USD (`docs/tickers/`). The thesis uses no edge from the graph.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, with hourly bars from Coinbase Exchange.
- Horizon: hourly. The rule acts on each hourly bar.
- Crash hour, unchanged: `ratio(return(price, 1), volatility(price, 720)) < −4 and return(price, 1) < −0.05`.
- Hold: a coin is held long while any of its last 168 hours was a crash hour: `mean(crash, 168) > 0`. A new crash in the week starts the week again.
- Sizing: `side: long`, equal shares among the coins held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.
- Parameters: `one: 1`, `window: 720`, `entry_low: −4`, `drop: −0.05`, `hold: 168`, `none: 0`. Only `hold` changes, from 24. No other length is tried.

## The result expected, and what refutes it

Expected: fewer trades than the predecessor's, because crashes come in clusters, and a coin held in perhaps 10% to 20% of hours. Costs for each hour held should fall to a quarter or less of the predecessor's. The Sharpe ratio after costs should be above zero and above the predecessor's.

Refuted if any of these holds:

- The mean return after costs in the hours held is at or below that of 1/N in the same hours. Then the week holds only the coins' drift.
- Random books with the same exposure do as well: a null p-value above 0.05.
- The deflated Sharpe ratio, over the family's four trials, is below the harness's level.

The main risk is a crash that starts a longer fall, as in March 2020, May 2022 and November 2022. A week's hold takes far more of that fall than a day's does.
