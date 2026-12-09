# Crypto 180-day momentum on BTC and ETH, half the book a coin and half size in a correction

Draw `draw-1209110201`: a revise draw for `crypto-momentum-180d-correction` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## What failed in `crypto-momentum-180d-correction`

- **Its drawdown was 75.6%,** so its thesis, which asked for less than 75%, was refuted. The fall ran from 2018-01-13 to 2020-04-21, as in `crypto-momentum-180d`.
- **The edge didn't hold after the source's sample.** From 2019, its Sharpe ratio was +0.70 against BTC-USD's +0.83.
- **One coin alone can have the whole book.** When only one coin's 180-day trend is up, the rule puts the whole book in it. Its write-up names this as what is left to fix. In `crypto-momentum-90d-capped`, a cap of half the book a coin came with a drawdown of 67% against 87% for `crypto-momentum-90d`. The cap and the halving weren't tested together.

## The claim

Capping each coin at half the book, as well as halving a coin's share while its 30-day return is below zero, cuts the drawdown of `crypto-momentum-180d-correction`, and keeps its Sharpe ratio after costs.

## The mechanism

When only one of the two coins trends up, the other coin's fall is often the start of a fall in both. BTC-USD and ETH-USD move together, and a coin that falls first tells something about the other. The old rule then doubles its stake in the coin left, at the time when the risk is highest. With the cap, the half of the book that the falling coin leaves goes to bills. The cap also cuts the trades: a coin whose trend turns doesn't make the rule buy more of the other coin. Who loses to it: holders who move the money from a falling coin into the coin still rising, and so keep the whole book in a market that is turning.

**The evidence against it.** The cap also cuts the gain when one coin rises alone for a long time, as BTC-USD did in parts of 2019 to 2021 and 2023 to 2024. The mean gross exposure falls. If those times gave much of the return, the Sharpe ratio can fall too. Also, the cap was chosen because it worked in `crypto-momentum-90d-capped`, so this trial is not independent of that result.

## The sources

- Goulding, Harvey and Mazzoleni (2023), "Momentum turning points", *Journal of Financial Economics* 149(3), 378–406, doi:10.1016/j.jfineco.2023.05.007, for the halving in a Correction, as `crypto-momentum-180d-correction` cites it. Its main sample ends on 2018-12-31. It was published in 2023. The paper has no crypto (#2291).
- Liu and Tsyvinski (2021), for momentum in crypto (#1158).
- The records of `crypto-momentum-180d-correction` and `crypto-momentum-90d-capped`. Their results were read before this rule was chosen, so the whole test is in sample for the choice of the cap.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is unchanged.
- **Share:** each coin held has half the book, at most. So when one coin alone is held, the other half is in bills. This is the change.
- **Correction:** if the coin's return over the last 30 daily bars is below zero, its share is halved, to a quarter of the book. This is unchanged.
- The rest is in three-month bills.

The cap of a half is 1/N of two coins, as in `crypto-momentum-90d-capped`. No value was tuned: one value of each parameter is tested, once. The benchmark is the same as `crypto-momentum-180d-correction`'s.

## The result expected, and what refutes it

Expected: a drawdown under 70%, a Sharpe ratio after costs not below `crypto-momentum-180d-correction`'s on the same data, a lower return a year, and less turnover.

Refuted if the drawdown is 70% or more, or if the Sharpe ratio after costs is below `crypto-momentum-180d-correction`'s on the same data. The deflated Sharpe ratio now counts 9 trials, and the family's candidates pass it by little, so a label of rejected is possible even if the thesis holds.
