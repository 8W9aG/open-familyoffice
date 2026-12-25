# Futures risk parity, unlevered, with slow weights

Draw `draw-1203231654`: a revise draw for `futures-risk-parity-unlevered` (weekly, futures). `futures-risk-parity-unlevered` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Slower inverse-volatility weights cut the unlevered futures risk-parity book's rebalancing costs, with its mix kept.
- **Rule:** Each week, hold ES, NQ, ZN and ZB long, weighted inverse to their 252-day volatility, at a gross of 1, with no volatility target.
- **Result:** Sharpe +0.57 against the benchmark's +0.65 from 2001 to 2026, with a drawdown of 22% against 26%; candidate.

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

## The result

The test: `scripts/backtest.py futures-risk-parity-slow-weights --family`, on Yahoo's daily continuous ES, NQ, ZN and ZB futures from 2001-09-25 to 2026-12-03 (6,365 periods), with idle cash at the three-month bill rate and UK tax. The 252-day window starts the run nine months after the old rule's. The run also reran the family's two other members, so each counts 3 trials. Both stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.525 against the level 0.95, over the family's 3 trials. StepM doesn't reject a zero alpha, and the mean excess over 1/N after costs and tax is −0.020% a period.

| Metric | This revision, net | `futures-risk-parity-unlevered`, net | 1/N, this run |
| --- | --- | --- | --- |
| Span | 2001-09-25 to 2026-12-03 | 2000-12-19 to 2026-12-03 | 2001-09-25 to 2026-12-03 |
| A year | +2.0% | +1.6% | +3.8% |
| Volatility | 6.7% | 6.5% | |
| Sharpe ratio over bills | +0.06 | +0.00 | +0.42 |
| Max drawdown | −23.2% | −22.7% | −30.1% |
| Turnover a year | 69% | 139% | |
| Costs, share of capital | 42.0% | 43.0% | |
| Costs, share of the Sharpe ratio before costs | 43% | 47% | |
| DSR, over 3 trials | 0.525 | 0.369 | |

After the source's sample end (2010-12-31), the Sharpe ratio is +0.39 against 1/N's +0.71. Before it, +0.24 against +0.21. So the edge didn't hold after the source.

**The thesis held in part.** Turnover fell by half, from 139% a year to 69%, and the Sharpe ratio over bills rose from +0.00 to +0.06. Those are the two stated refutations, and neither happened. But the expected cause did not happen: costs stayed at 42% of capital, about 1.7% a year, against the expected 35% or less. Half the turnover saved about 0.1% a year, not the 0.2% to 0.5% that the thesis estimated. With no target scaling, the book stayed at its full gross, so it rolled a little more notional. So the small rise in the Sharpe ratio is not from costs saved. It comes from the other weights and from the shorter span, which leaves out most of 2001's fall in NQ and ES. Over the same span, 1/N's Sharpe ratio is 0.42, not 0.29.

**The rolls are the cost, not the rule.** The rebalances now cost about 0.1% a year, so almost all of the 1.7% a year comes from the rolls and the fees. Each roll trades the whole book twice, at a spread that the harness estimates from daily ranges at 14 to 53 bp, where a one-tick spread is about 1 bp (#1659). No rule that holds these four futures can avoid that charge. The book also misses the bill rate on its notional (#1129). These two harness issues, not the rule's speed, keep this family under the bills. A further revision of the rule can't test risk parity on futures until one of them is fixed.

## What it did without

- **Quoted futures spreads.** Each roll pays the range estimate (#1659). Recorded `databento-cme-globex` under `wanted`.
- **The bill rate on the futures' notional.** The harness funds a future from cash (#1129).
- **Adjusted futures.** The returns include Yahoo's roll jumps (#464).

## Literature issues opened

None. Its sources are reviewed already.

## Note, 2026-12-13: protocol version 10

From 2026-12-13 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio at each roll of a stated rule. The gap between two contract months is then no longer a return, and each roll pays two fills on its own bar. On the rerun, the Sharpe ratio is +0.57, against +0.34 before, and the DSR is 0.988, against 0.816. The verdict moves from "rejected" to "candidate".
