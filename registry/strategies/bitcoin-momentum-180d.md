# Bitcoin 180-day time-series momentum, rebalanced weekly

Draw `draw-1202082149`: a revise draw for `crypto-momentum-180d` (weekly, crypto), in the `crypto-momentum` family. `crypto-momentum-180d` stays published unchanged. This thesis was written before any test.

## What failed in `crypto-momentum-180d`

It held BTC-USD and ETH-USD each week where the coin's 180-day return was above zero, in equal shares, and bills otherwise. It is a candidate: a net Sharpe ratio of 0.98, above 1/N's 0.94, and a DSR of 0.997 over its family's 3 trials. But costs took 79% of its Sharpe ratio before costs, more than the 90-day rule's 67%, though its turnover fell from 2.23% to 1.38% a rebalance. Its write-up left that unexplained.

## The claim

The costs come mostly from rebalancing, not from the trend flipping. With both coins held, the rule trades them back to equal shares every week as their prices drift apart, and on these coins' spreads that costs as much as the signal earns. Holding BTC-USD alone, on the same signal, removes that rebalancing. Its trades are then only the trend's entries and exits, so costs fall well under the 79% share, and the net Sharpe ratio stays near 0.98.

## The mechanism

As in `crypto-momentum-180d`: crypto returns continue over months, from attention, adoption and leverage cycles (Liu and Tsyvinski 2021). The cost claim is mechanical: a book of one asset held at a full share has no weights to restore between signal changes.

## The sources

- Liu and Tsyvinski (2021), as `crypto-momentum-180d` cites it. #1158 holds its review.
- `crypto-momentum-180d`'s run.

## The exact rule

`crypto-momentum-180d`'s rule with one change: the ticker is BTC-USD alone, not BTC-USD and ETH-USD. Each ISO week, hold BTC-USD while its return over the last 180 daily bars is above zero, and bills otherwise. `family: crypto-momentum`. Benchmark: BTC-USD bought and held, the default for one ticker.

Dropping ETH also changes what the book can earn. ETH-USD's rise from 2016 is no longer in it. So the return can fall for that reason alone, which is why the thesis is judged on costs and the Sharpe ratio.

## The result expected, and what refutes it

Expected: costs well under 79% of the Sharpe ratio, ideally under a third, and a net Sharpe ratio of at least 0.9.

Refuted if costs still take more than half of the Sharpe ratio, or the net Sharpe ratio is below 0.9, or the deflated Sharpe ratio, over its family's trials, is below the harness's level.
