# Crypto: buy the week after an abnormal fall

Draw `draw-1203092804`: a revise draw for a daily strategy in the crypto market, on `crypto-abnormal-day-momentum`. This unit is a new trial in that unit's family. This thesis was written before any test.

## The claim

After a day on which a coin's return is abnormally low, the coin rebounds over the next week. So hold BTC-USD and ETH-USD long, in equal shares, for the seven days after an abnormal fall, and hold bills otherwise. This rule earns more a unit of risk, after costs, than holding the two coins.

## What failed in the unit it revises

`crypto-abnormal-day-momentum` held each coin for one day in the direction of an abnormal day, long after a rise and short after a fall. It was rejected, with a Sharpe ratio of −2.94. Two things failed:

1. **The direction.** After a rise the next day didn't go on. After a fall the next day tended to bounce, most of all for bitcoin (mean −1.11% in the rule's direction, t −2.28). So the short side lost.
2. **The costs.** The rule traded only on the days after a shock. Then the bar's range is widest, and the harness's range-based spread estimate (#1175) is largest. Each one-day round trip cost about 1% of the position, about twice the gross loss.

This revision changes both. It doesn't short, and it holds long only after a fall, which is the side that bounced. It holds for seven days, not one, so one round trip's cost is spread over a week of return.

**A warning about this revision.** The bounce after a fall was seen in the earlier unit's own diagnostic, on the same bars. So this rule is fitted, in part, to data that it is tested on. The family's deflated Sharpe ratio counts both trials, but it can't remove that bias. Only the days after this thesis's date are out of sample.

## The mechanism

A large fall in a coin forces sellers who don't choose to sell: leveraged longs liquidated on perpetual-swap venues, and holders whose margin or stop-loss orders fire. Their sales push the price below what the holders who stay think it is worth. When the forced selling stops, the price recovers part of the fall. The traders who lose to the rule are the forced sellers, and the late sellers who sell in panic after the fall. The rule is the liquidity provider, and it is paid for taking the risk on the worst days.

A week is this thesis's choice of how long the recovery takes. It wasn't tuned.

## The sources

- Caporale, G. M. and Plastun, A. Momentum effects in the cryptocurrency market after one-day abnormal returns. *Financial Markets and Portfolio Management*. <https://doi.org/10.1007/s11408-020-00357-1>. The unit that this one revises rests on its title. Its full text is behind Springer's login (#1472).
- Chevapatrakul, T. and Mascia, D. V. Detecting overreaction in the Bitcoin market: a quantile autoregression approach. *Finance Research Letters*. <https://doi.org/10.1016/j.frl.2018.11.004>. Its title says that it tests for overreaction in bitcoin. Its page refused this run (403), so its findings, sample end and publication date weren't read. It isn't used for the rule.
- So the spec has no `source`, and the backtest has no out-of-sample split.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Horizon: daily. The rule acts on each daily bar.
- Signal: `z = zscore(return(price, 1), 365)`, the day's return as a z-score over the last 365 daily returns, as in the unit that it revises. A day is an abnormal fall when `z < −2`.
- Hold: a coin is held long while any of its last 7 days was an abnormal fall: `mean(z < −2, 7) > 0`.
- Sizing: `side: long`, equal shares among the coins held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.
- Parameters: `one: 1`, `year: 365`, `entry_low: −2`, `hold: 7`, `none: 0`. The threshold and window are the earlier unit's. The hold of 7 is new, and wasn't tuned.

## The result expected, and what refutes it

Expected: a positive mean return after costs on the days it holds a coin, a Sharpe ratio after costs above the 1/N buy-and-hold's, and a far smaller drawdown than the coins', with the book in a coin on about a quarter of the days.

Refuted if its mean return after costs on the days it holds a coin is at or below the bill rate, or if its deflated Sharpe ratio over the family is below the harness's level. The rule is out of the market on most days, so it may earn less in total than the coins. That alone doesn't refute the rebound, but it fails the harness's test against the benchmark.
