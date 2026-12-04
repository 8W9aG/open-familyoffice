# Crypto 90-day momentum on BTC and ETH, smoothed over four weeks, half the book a coin

Draw `draw-1204052222`: a revise draw for `crypto-momentum-90d-capped` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, with `crypto-momentum`, `crypto-momentum-90d`, `crypto-momentum-180d`, `bitcoin-momentum-180d` and `crypto-momentum-90d-capped`, which stay published unchanged. This thesis was written before any test.

## What failed in `crypto-momentum-90d-capped`

It holds each of BTC-USD and ETH-USD at 50% of the book while the coin's 90-day return is above zero, and bills otherwise. It is a candidate: Sharpe +1.01 against 1/N's +1.00, with a drawdown of 67% against 89%. But three things failed or warned:

- **Costs.** The `trading speed` warning says the costs take 92% of the Sharpe ratio before costs. Its turnover is 1.61% a period, and the costs are far above Carver's ceiling.
- **Excess and StepM.** Its mean excess over the benchmark after costs and tax is below zero, and StepM doesn't reject zero alpha.
- **After the source.** From 2022 to 2026 its Sharpe ratio was +0.01, against 1/N's +0.31.

Its write-up names the cause that it left: a coin near a 90-day return of zero can flip each week. The raw 90-day return is noisy at the threshold. Each week it adds seven new daily returns and drops the seven from 90 days ago, so a large move that leaves the window can flip the signal although the price this week did nothing. Each flip trades half the book.

## The claim

Replace the raw 90-day return with its mean over the last 28 daily bars (four weeks). A coin holds its half of the book while that smoothed signal is above zero. The smoothed signal changes sign less often, so the rule flips fewer times, its turnover and costs fall, and its Sharpe ratio after costs rises above `crypto-momentum-90d-capped`'s +1.01.

## The mechanism

The signal is still crypto's time-series momentum: returns continue over weeks to months, through attention, slow adoption and leverage cycles (Liu and Tsyvinski 2021). Who loses to it is as before: holders through long crypto bear markets.

The change is in the filter. A time-series momentum signal and a moving-average signal are each a weighted sum of past returns (Levine and Pedersen 2016). The raw 90-day return gives each of the last 90 days the same weight and then drops a day at once. The mean of the 90-day return over 28 bars gives the most recent and the oldest days a lower weight: the weight rises over the first 28 days, is flat to day 90, and falls to zero by day 117. So a day's return enters and leaves the signal over four weeks, not in one step. That removes the drop-off flips. The cost is lag: the smoothed signal turns about two weeks later than the raw one, so it gives up some return at each real turn.

## The sources

- Liu and Tsyvinski (2021), *Risks and returns of cryptocurrency*, *The Review of Financial Studies* 34(6), 2689–2727, as the family cites it. #1158 holds its review. Its sample end is not stated in the parts read, so the spec gives only the year it was published, as `crypto-momentum-90d-capped`'s does.
- Levine and Pedersen (2016), *Which trend is your friend?*, *Financial Analysts Journal* 72(3), for trend signals as weighted sums of past returns.
- Moskowitz, Ooi and Pedersen (2012), *Time series momentum*, reviewed in `docs/literature/time-series-momentum.md`, for sizing each asset on its own signal.
- Carver (2015), *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`, for the ceiling on costs.
- `crypto-momentum-90d-capped`'s run and write-up.

## The exact rule

`crypto-momentum-90d-capped`'s rule with the condition smoothed.

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange.
- Horizon: weekly, at the start of each ISO week.
- Parameters: `lookback: 90`, `smooth: 28`, `zero: 0`, `cap: 0.5`.
- Condition: `mean(return(price, lookback), smooth) > zero`.
- Sizing: `weights: equal`, `side: long`, `cap: 0.5`. Both coins qualify: 50% each. One coin qualifies: 50% in it and 50% in bills. None: 100% bills.
- Benchmark: 1/N of BTC-USD and ETH-USD, bought and held.
- `family: crypto-momentum`.

## The result expected, and what refutes it

Expected: turnover under `crypto-momentum-90d-capped`'s 1.61% a period, lower costs, and a Sharpe ratio after costs above its +1.01. The drawdown should stay near its 67%, since the cap is the same.

Refuted if the Sharpe ratio after costs is not above +1.01, or if turnover doesn't fall below 1.61%. The weekly trades back to 50% each, as prices drift, are not changed by this rule, so the turnover can't fall to zero. The DSR now counts six trials in the family, so a pass of the DSR is a higher bar than for `crypto-momentum-90d-capped`. Beating 1/N on return is not expected.
