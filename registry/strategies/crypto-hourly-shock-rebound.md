# Crypto: buy the day after an hourly crash

Draw `draw-1203195541`: an explore draw for an hourly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** After an hourly crash, bitcoin and ether recover part of the fall over the next day.
- **Rule:** Hold BTC-USD and ETH-USD long for the 24 hours after an hourly return below −4 standard deviations of the last 720 hours, else bills.
- **Result:** Sharpe −1.56 against 1/N's +0.80 from 2015 to 2026, with a drawdown of 100% against 90%; rejected.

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

## A change to the rule before the test

The first run, with `zscore(return(price, 1), 720)`, didn't finish in 20 minutes. The interpreter computes each of the 720 returns in the window again at each bar, and `mean(..., 24)` multiplies that by 24. So the spec reads the signal as `ratio(return(price, 1), volatility(price, 720))`: the hour's return over the standard deviation of the last 720 hourly returns. That is the z-score with its mean set to zero. The mean of an hourly return is about a hundredth of its standard deviation, so the two rules differ by about 0.01 of a z-score. The change was made before any result was seen, and nothing else changed.

## The result

The test: `scripts/backtest.py crypto-hourly-shock-rebound`, on Coinbase Exchange's hourly bars from 2015-02-01 to 2026-12-03 (103,771 hours), with idle cash at FRED's three-month bill rate. The rule holds only long positions, so the verdict's excess is after UK tax. The returns are before it.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.079 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over the benchmark is −0.000137 an hour.

| Metric | Strategy, net | BTC-USD bought and held |
| --- | --- | --- |
| Total | −99.98% | +19,765% |
| A year | −51.5% | +56.4% |
| Volatility | 78.2% | 70.1% |
| Sharpe ratio | −0.68 | +0.96 |
| Max drawdown | −100.0% | −84.2% |

1/N of the two coins earned +44.2% a year, with a Sharpe ratio of +0.84 and a drawdown of 90.2%. The rule was in a coin in 11.9% of hours, with a mean gross exposure of 11.6%. Its turnover was 0.91% of the book an hour, about 950 times the book over the run.

**After the source.** The record splits at the paper's publication year, 2022. Before it the Sharpe ratio was −0.44 against the benchmark's +1.06. After it, over 34,388 hours, it was −2.71 against +0.85. The edge didn't hold after the source.

**The thesis did not hold, but the rebound is there before costs.** A diagnostic on the same Coinbase bars, outside the harness, measured the return after each crash hour (z < −4). These shocks cluster, so the t-statistics overstate the evidence:

| Coin | Crash hours | Next 1 h | Next 6 h | Next 24 h |
| --- | --- | --- | --- | --- |
| BTC-USD | 492 | +0.31% (t 3.1) | +0.56% (t 3.5) | +0.58% (t 2.2) |
| ETH-USD | 400 | +0.39% (t 3.2) | +0.79% (t 3.2) | +1.45% (t 3.3) |

So prices do overreact to a crash hour, as the source says. For bitcoin, most of the rebound comes in the first hours, not from 6 to 24 hours after. The harness fills a decision one bar after the bar that it reads, so it misses the first hour. The diagnostic rebuilt the rule's book with that timing. It matched the harness's net returns with a correlation of 0.99, and its gross log return over the run was +0.86. The harness's net log return was −8.58. So the costs took about 9.4 in log return, about 1% for each time the book turned over. The rule buys in the hours when a bar's range is widest, and the range-based spread estimate (#1175) is largest in exactly those hours.

The harness's trading-speed check says that the return before costs isn't positive. It sums the simple returns and adds the costs as a share of the starting capital. Once the book had lost most of its capital, each cost in dollars was small against the starting capital. So that check understates the costs here. It doesn't show that the gross return was negative.

## What it did without

- **The paper's full text.** The publisher and DOAJ refused this run (403), so the rule rests on the abstract. The paper's filter sizes, data and sample dates aren't known. The threshold of −4 and the 24-hour hold are this unit's own, and the spec gives no sample end, so the split is at the year of publication.
- **Quoted spreads.** The range-based estimate is the worst case for a rule that buys in crash hours. With quoted spreads of a few basis points, the gross rebound above would be a candidate for a new trial in this family. A dataset of quoted spreads is under `wanted`.
- **Entry in the hour after the shock.** The largest part of the rebound is in the first hour. A harness that fills at the close of the shock hour would catch it, but that fill is not realistic with hourly bars.
- **Survivors.** BTC and ETH are the two coins that survived and grew most. Their prices are from Coinbase, a regulated venue, so this unit holds only regulated coins.

## Literature

- Miralles-Quirós and Miralles-Quirós (2022): #1790. Its full text needs a copy that this run can read.
