# Crypto 180-day time-series momentum on BTC and ETH, rebalanced weekly

Draw `draw-1202050025`: a revise draw for `crypto-momentum-90d` (weekly, crypto). It is a new trial in the same family as `crypto-momentum` and `crypto-momentum-90d`, which stay published unchanged. This thesis was written before any test.

## What failed in `crypto-momentum-90d`

It held BTC-USD and ETH-USD each week where the coin's 90-day return was above zero, and bills otherwise. It was a candidate (DSR 0.993 over 1 trial), but:

- **Costs still took 67% of its Sharpe ratio** before costs, over the limit of a third.
- **Its net Sharpe ratio, 0.71, trailed 1/N's 0.94**, and the excess over 1/N was negative.
- **Its own slice table shows why:** coin-weeks with a negative 90-day return still earned +0.66% a week on average before costs, with a t-statistic of 1.39. Stepping out after a 90-day dip skipped weeks that paid.

## The claim

A 180-day lookback flips less often and stays in through dips shorter than half a year. So it pays less in costs, under a third of the Sharpe ratio, and keeps more of the coins' up-weeks, lifting the net Sharpe ratio above `crypto-momentum-90d`'s 0.71.

## The mechanism

As in `crypto-momentum-90d`: crypto returns continue over weeks to months, through attention, slow adoption and leverage cycles (Liu and Tsyvinski 2021). A longer lookback reads the slower of those cycles. It exits only on falls that last, such as 2018 and 2022, and holds through the sharp but brief drops inside bull markets. The ones who lose to it are the holders through long bear markets.

## The sources

- Liu and Tsyvinski (2021), *The Review of Financial Studies* 34(6), 2689–2727, as `crypto-momentum-90d` cites it. #1158 holds its review.
- Liu, Tsyvinski and Wu (2022), reviewed in `docs/literature/crypto-risk-factors.md`.
- `crypto-momentum-90d`'s run and its slice table.

## The exact rule

`crypto-momentum-90d`'s rule with one value changed: `lookback: 180` in place of 90. At the start of each ISO week, hold BTC-USD and ETH-USD where the coin's return over the last 180 daily bars is above zero, in equal shares, and bills otherwise. Benchmark: 1/N of the two. The rule's shape is unchanged, so it is a trial in the same family. The ledger keys trials by unit id, so its DSR will count 1 trial, not the family's 3 (#1217).

## The result expected, and what refutes it

Expected: lower turnover than the 90-day rule's 2.23% a rebalance, costs at or under a third of the Sharpe ratio, and a net Sharpe ratio above 0.71.

Refuted if costs still take more than a third of the Sharpe ratio, or the net Sharpe ratio is at or below 0.71, or the deflated Sharpe ratio is below the harness's level.
