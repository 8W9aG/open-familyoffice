# Crypto: buy the week after an abnormal fall

Draw `draw-1203092804`: a revise draw for a daily strategy in the crypto market, on `crypto-abnormal-day-momentum`. This unit is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** After an abnormally low day, a coin rebounds over the next week.
- **Rule:** Hold BTC-USD and ETH-USD long for the 7 days after a daily return below −2 z-scores, else bills.
- **Result:** Sharpe −0.82 against the 1/N book's +0.96 from 2016 to 2026, with a drawdown of 99% against 89%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-abnormal-fall-rebound-week`, on Yahoo Finance's daily bars from 2015-09-25 to 2026-12-03 (4,088 periods), with idle cash at FRED's three-month bill rate. The first 365 daily returns warm up the z-score. The rule holds only long positions, so the verdict's excess is after UK tax. The returns are before it.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 2 trials. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over the benchmark is −0.002597 a period.

| Metric | Strategy, net | BTC-USD bought and held |
| --- | --- | --- |
| Total | −97.5% | +24,757.6% |
| A year | −28.0% | +63.7% |
| Volatility | 41.4% | 65.6% |
| Sharpe ratio | −0.63 | +1.05 |
| Max drawdown | −98.0% | −83.4% |

1/N of the two coins earned +58.0% a year, with a Sharpe ratio of +1.01 and a drawdown of 88.6%. The rule held a coin on 839 of the 4,088 days, and its mean gross exposure was 18.5%. On those days its mean net return over bills was −0.35% a day, the median −0.53%, with a t of −2.12, and 44% of the days were above bills. Costs, summed over the run as a share of capital, were 92.5%, and the turnover was 4.5% of the book a day. The harness's trading-speed check says that the return before costs isn't positive either.

**The thesis did not hold.** The earlier unit's diagnostic saw a bounce on the day after a fall. Over a week, there is no rebound to pay for the entry. The revision fixed the earlier unit's short side and cut its loss a year by about half. But its return before costs is still not positive, so a cheaper spread alone would not make it pass.

The costs are still large. The rule buys on the most volatile days, when the range-based spread estimate (#1175) is widest. The equal shares also rebalance each day when a second coin enters or leaves the book, which adds turnover.

## What it did without

- **A source.** Neither paper's full text was read: Springer's login and ScienceDirect's 403 stopped this run. So the rule is this unit's own, the spec has no `source`, and there is no out-of-sample split. The rebound was suggested by the earlier unit's diagnostic on the same bars, so even this rejection is a test on fitted data.
- **Quoted spreads.** Yahoo has no quotes, and the range-based estimate is the worst case for a rule that buys on volatile days. A dataset of quoted spreads is under `wanted`. It would not change the verdict, because the return before costs isn't positive.
- **A survivor sample.** BTC and ETH are the two coins that survived and grew most. Yahoo's data drops dead coins, whose falls had no rebound.
- **Regulated venues.** Yahoo's crypto prices are a composite of unregulated exchanges.

## Literature issues opened

- Issue #1472: Caporale and Plastun, already open.
- Issue #1633: Chevapatrakul and Mascia, *Finance Research Letters*.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2016-07-27, not 2015-09-25. The Sharpe ratio went from -0.63 to -0.68. The verdict doesn't change: rejected.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 65 of 3,794 days change by more than 0.02 points, and the largest change is 0.13 points. The Sharpe ratio goes from −0.832 to −0.824, the return a year goes from −31.7% to −31.5%, and the largest drawdown goes from 98.7% to 98.6%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
