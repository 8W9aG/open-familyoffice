# Crypto: buy the day after an hourly crash of 5% or more

Draw `draw-1212170408`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-hourly-shock-rebound`, so it is a new trial in that family. This thesis was written before any test.

## In brief

- **Claim:** After an hourly crash of 5% or more, bitcoin and ether recover more than a round trip's fees over the next day.
- **Rule:** Hold BTC-USD and ETH-USD long for the 24 hours after an hourly fall of 5% that is also below −4 standard deviations, else bills.
- **Result:** Sharpe −0.18 against 1/N's +0.80 from 2015 to 2026, with a drawdown of 87% against 90%; rejected.

## The claim

After an hour in which a coin falls by 5% or more, and also by more than 4 standard deviations of its last 720 hourly returns, the coin recovers more than the cost of a round trip over the next day. So hold BTC-USD and ETH-USD long, in equal shares, for the 24 hours after such a crash in that coin, and hold bills otherwise. This rule earns more a unit of risk, after costs, than holding the two coins.

## What failed in the unit that this revises

`crypto-hourly-shock-rebound` held a coin for 24 hours after any hour with a z-score below −4. It was rejected: a Sharpe ratio of −0.68 against 1/N's +0.84, and a drawdown of 100%. Its write-up found a rebound before costs. After a crash hour, ETH-USD rose by 1.45% on average over the next 24 hours, and BTC-USD by 0.58%. But the costs took about 1% each time the book turned over, and the book turned over about 950 times.

That write-up put most of the cost on the range-based spread estimate. This unit reads the cost model again. `BTC-USD` and `ETH-USD` pay `coinbase-advanced-us` fees: a taker fee of 0.9% of each fill, at the Intro tier (`open_familyoffice/costs/costs.py`). The spread estimate is monthly and lagged by a month (`open_familyoffice/costs/spreads.py`), so it isn't widest in the crash hour itself. So a round trip of the full book costs about 1.8% in fees alone, and the spread adds to that. The mean rebound of both coins is below that cost.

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

## The result

The test: `scripts/backtest.py crypto-hourly-deep-crash-rebound`, on Coinbase Exchange's hourly bars from 2015-02-01 to 2026-12-12 (103,984 hours), with idle cash at FRED's three-month bill rate. The rule holds only long positions, so the verdict's excess is after UK tax. The returns are before it. The run ended with a segmentation fault after it wrote its record, so the record is complete. Segmentation faults on this machine come from its CPU (#1793), not from the repo's code.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.020 against the level 0.95, over the family's 2 trials. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark is −0.000086 an hour.

| Metric | Strategy, net | BTC-USD bought and held |
| --- | --- | --- |
| Total | −58.4% | +17,602% |
| A year | −7.1% | +54.7% |
| Volatility | 35.3% | 77.5% |
| Sharpe ratio | −0.10 | +0.96 |
| Max drawdown | −85.4% | −90.5% |

1/N of the two coins earned +39.0% a year, with a Sharpe ratio of +0.82 and a drawdown of 90.2%.

**The floor did what it was for, but not enough.** The rule made 125 trades. It was in a coin in 3.7% of hours, against the predecessor's 11.9%. Its turnover was 0.26% of the book an hour, about 272 times the book over the run, against the predecessor's 950 times. The net loss fell from −99.98% to −58.4%. But the rule still lost money.

**The rebound is about equal to the fees.** At a taker fee of 0.9% of each fill, 272 turnovers of the book cost about 2.4 in log return. The net log return was −0.88. So before the fees, the rule's log return was about +1.6. This is an estimate from the turnover, not a separate run. In the 3,832 hours that it held a coin, its mean net return was +0.017% an hour. The fees were about 0.064% of each such hour. So its return before fees was about +0.08% an hour, or about 1.9% over a 24-hour hold. That is about the 1.8% that a round trip pays in fees. 1/N's mean return in the same hours was +0.057% an hour. So the rule buys hours that are better than the coins' average hours, but the fees take all of that and more.

**After the source.** The record splits at the paper's publication year, 2022. Before it, over 69,383 hours, the Sharpe ratio was −0.14 against the benchmark's +1.15. After it, over 34,601 hours, the Sharpe ratio was +0.67 against +0.52, but the mean excess over the benchmark was still negative, −0.000022 an hour. Only 17 of the 125 trades were after the split, so the span after the source is too thin to show that the edge held.

**The thesis did not hold.** Its mean return after costs in the hours that it held a coin, +0.017% an hour, was above the bill rate, so the first test of refutation passed. But its deflated Sharpe ratio, 0.020, is far below the level of 0.95, which refutes it. The pool check also refused it: a null p-value of 0.93 against 0.05, and an in-market PSR of 0.71 against 0.95.

**The family.** This is the family's second trial. The predecessor's record was run again so that it counts 2 trials. Its verdict stays rejected.

## What it did without

- **A lower fee tier.** The harness charges the Intro tier of Coinbase Advanced, 0.9% for a taker fill. A trader with more volume pays far less, and a maker order pays 0.5% at this tier. The rule's return before fees was about equal to the round trip at the Intro tier. So the result depends mostly on the fee, not on the signal. A revision that rests on a lower tier must say who can trade at it.
- **The paper's full text** (#1790). The floor of 5% and the 24-hour hold are this family's own.
- **Quoted spreads.** The spread is the monthly range-based estimate, lagged by a month. The predecessor's `wanted` entry for quoted crypto spreads still applies.
- **Survivors.** BTC and ETH are the two coins that survived and grew most.

## Literature

- Miralles-Quirós and Miralles-Quirós (2022): #1790, already open. This unit cites no new source.
