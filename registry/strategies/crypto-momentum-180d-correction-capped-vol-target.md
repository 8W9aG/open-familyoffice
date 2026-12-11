# Crypto 180-day momentum on BTC and ETH, capped, halved in a correction, and scaled to a 40% volatility

Draw `draw-1211084854`: a revise draw for `crypto-momentum-180d-correction-capped` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## What failed in `crypto-momentum-180d-correction-capped`

- **Its drawdown was 65.8%.** The fall ran from 2018-01-13 to 2020-04-21. In the first quarter of 2018 the cap didn't bind, because both coins were held, and the rule lost 30%.
- **The edge didn't hold after the source's sample.** From 2019, its Sharpe ratio was +0.74 against BTC-USD's +0.83.
- **The family's deflated Sharpe ratio rejected it.** Over 10 trials its deflated Sharpe ratio fell to 0.944, under the level of 0.95.

## The claim

Scaling the book of `crypto-momentum-180d-correction-capped` down to a 40% annual volatility on the last 90 daily bars cuts its drawdown, and lifts its Sharpe ratio after costs, most of all from 2019.

## The mechanism

The cap and the halving cut the share only when one coin's trend turns. At a peak such as January 2018, both coins' 180-day trends are still up and the 30-day returns are often still up, so the rule holds the whole book in two coins whose volatility is at its highest. Crypto volatility clusters, so a book scaled by its trailing volatility holds less at a peak of volatility. Harvey et al. trace the gain to the leverage effect: volatility rises after losses, so the scaled book falls, which works like momentum. Harvey et al. (2018) find that volatility scaling lifts the Sharpe ratio of risk assets, and in this family `bitcoin-momentum-180d-vol-target` cut the drawdown of `bitcoin-momentum-180d` from 72% to 58% and lifted its Sharpe ratio from +0.98 to +1.05. Who loses to it: holders who keep a fixed share through a peak of volatility.

**The evidence against it.** Crypto volatility rises in rallies too, so the scale cuts the position in some up-moves, and the return a year falls. The parent's mean gross exposure was already 49.7%, and its book volatility 47.2%, so a 40% target binds less than it did on Bitcoin alone. The target and the window are taken from `bitcoin-momentum-180d-vol-target`, whose result was read before this rule was chosen. So this trial is not independent of that one.

## The sources

- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1), for the volatility scale, as `bitcoin-momentum-180d-vol-target` cites it. `docs/literature/impact-of-volatility-targeting.md` reviews it. Its samples end in 2017. It was published in 2018. The paper has no crypto.
- Goulding, Harvey and Mazzoleni (2023), for the halving in a correction (#2291).
- Liu and Tsyvinski (2021), for momentum in crypto (#1158).
- The records of `crypto-momentum-180d-correction-capped` and `bitcoin-momentum-180d-vol-target`. Their results were read before this rule was chosen, so the whole test is in sample for the choice of the scale.

## What the dependency graph says

No research report exists yet for BTC-USD or ETH-USD in `docs/tickers/`. The rule uses no edge of the dependency graph.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is unchanged.
- **Share:** each coin held has half the book, at most. This is unchanged.
- **Volatility scale:** the capped book is scaled down so that its annual volatility over the last 90 daily bars is 40%. It is never scaled up. This is the change.
- **Correction:** then, if the coin's return over the last 30 daily bars is below zero, its share is halved. This is unchanged. The halving comes after the scale, so a coin in a correction holds less than the 40% target allows.
- The rest is in three-month bills.

The target of 40% and the window of 90 bars are those of `bitcoin-momentum-180d-vol-target`. No value was tuned: one value of each parameter is tested, once. The benchmark is the same as the parent's.

## The result expected, and what refutes it

Expected: a drawdown under 55%, a Sharpe ratio after costs above the parent's +1.16 on the same data, and from 2019 a Sharpe ratio above BTC-USD's.

Refuted if the drawdown is 55% or more, or if the Sharpe ratio after costs is not above the parent's on the same data. The deflated Sharpe ratio counts 11 trials, and the family's members are under the level or close to it, so a label of rejected is likely even if the thesis holds.
