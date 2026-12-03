# Futures risk parity, unlevered, with slow weights

Draw `draw-1203231654`: a revise draw for `futures-risk-parity-unlevered` (weekly, futures). `futures-risk-parity-unlevered` stays published unchanged. This thesis was written before any test.

## What failed in `futures-risk-parity-unlevered`

It holds ES, NQ, ZN and ZB with weights inverse to their 60-day volatility at a gross of 1, and each week it scales the book down to a 10% volatility. It was rejected: +1.6% a year, a Sharpe ratio over bills of +0.00, and a DSR of 0.426 over its family's 2 trials. Its costs came to 42.6% of capital, about 1.6% a year, and took 46% of its Sharpe ratio before costs. Carver's limit is a third (`docs/literature/advanced-futures-trading-strategies.md`).

The costs have two parts:

- **Rolls.** A held future is rolled four times a year, and each roll is two fills of the whole position. The harness charges half the spread on each fill. No futures ticker has a quoted spread, so the harness estimates it from daily ranges. On the stored bars, the mean monthly estimate is 40 bp for ES, 53 bp for NQ, 14 bp for ZN and 25 bp for ZB. At the rule's usual weights, that is about 1% a year. A one-tick spread is about 1 bp, so most of this charge is the estimate, not the market (#1659). No rule can change it.
- **Rebalances.** The rule trades 137% of the book a year: each week the 60-day volatilities move, and the target scaling moves the whole book when it binds. At a mean half-spread of about 13 bp, that is 0.2% to 0.5% a year. The rule decides this part.

The book also misses the bill rate on its notional, because the harness funds a future from cash (#1129). That is outside the rule too.

## The claim

The part of the cost that the rule decides comes from weights that move too fast. Weights from a year of volatility, with no target scaling, move slowly. So the rule trades at most half as much, and its net return rises by the cost saved, with the risk-parity mix kept.

## The mechanism

Risk parity weights bonds up, because their volatility is low. It earns the premium that leverage-averse investors leave in low-volatility assets (Asness, Frazzini and Pedersen 2012). The premium is in the mix, not in the weekly changes to it. A 60-day volatility is mostly noise from week to week, so each rebalance pays the spread to follow the noise. Carver blends a short volatility estimate with a long-run average and buffers positions, to save the same costs (`docs/literature/advanced-futures-trading-strategies.md`). At a gross of 1 the book's volatility is about 6.5%, so a 10% target binds only in a crisis, and then it sells into the widest spreads. Without it, the book keeps its full gross.

## The sources

- Asness, Frazzini and Pedersen (2012), "Leverage Aversion and Risk Parity", reviewed in `docs/literature/leverage-aversion-risk-parity.md`. Its sample ends in 2010, and it was published in 2012, as the family's specs give.
- Carver (2023), *Advanced Futures Trading Strategies*, reviewed in `docs/literature/advanced-futures-trading-strategies.md`, for the slow volatility estimate and the trading speed limit.
- `futures-risk-parity-unlevered`'s run.

## The exact rule

`futures-risk-parity-unlevered`'s rule with two changes: `vol_window: 252` in place of 60, and no `target_volatility`. Each week, ES, NQ, ZN and ZB are held long, weighted inverse to the standard deviation of their last 252 daily changes, at a gross of 1. Nothing is borrowed. `family: futures-risk-parity-vol-target`. The benchmark is 1/N of the four, held long.

## The result expected, and what refutes it

Expected: turnover at most half of the old rule's 137% a year, costs at most 35% of capital, and a net Sharpe ratio over bills above the old rule's +0.00. The rolls still charge the range estimate, so costs stay above a third of the Sharpe ratio before costs, and the verdict stays rejected unless #1659 or #1129 is fixed.

Refuted if turnover doesn't fall by half, or if the net Sharpe ratio over bills is not above the old rule's. The deflated Sharpe ratio over the family's 3 trials, below the harness's level, rejects the unit as usual.
