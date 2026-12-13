# Futures risk parity with volatility targeting, unlevered

Draw `draw-1202092112`: a revise draw for `futures-risk-parity-vol-target` (weekly, futures). `futures-risk-parity-vol-target` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The financing charge, not the risk-parity rule, sank `futures-risk-parity-vol-target`, so the same rule with no borrowing should do better.
- **Rule:** Each week, hold ES, NQ, ZN and ZB with inverse-volatility weights at a gross exposure of 1, with nothing borrowed.
- **Result:** Sharpe +0.50 against buy and hold's +0.49 from 2000 to 2026, with a drawdown of 22% against 31%; candidate.

## What failed in `futures-risk-parity-vol-target`

It weights ES, NQ, ZN and ZB inverse to their 60-day volatility at a gross of 2, and scales the book down to 10% volatility. It was rejected: +0.4% a year net, a Sharpe ratio of 0.09, and a DSR of 0.671, against 1/N held at +5.3% a year and 0.35. Two drags stand out in its record:

- **Financing paid 28.3% of starting capital.** The harness charges the bill rate plus the margin spread on gross exposure above 1. A futures position posts margin, not its notional, so a real book pays no such interest (#1129).
- **Costs took 72% of the Sharpe ratio** before costs.

## The claim

The financing charge, not the risk-parity rule, sank it. So the same rule at a gross of 1, with nothing borrowed, keeps most of the return before costs and pays no financing, and earns a net Sharpe ratio at least 1/N's 0.35.

## The mechanism

As in `futures-risk-parity-vol-target`: risk parity weights bonds up, because their volatility is low, and earns the premium that leverage-averse investors leave in low-volatility assets (Asness, Frazzini and Pedersen 2012). Volatility targeting cuts exposure when volatility clusters (Harvey et al. 2018). At a gross of 1 the book's volatility falls below 10% in most weeks, so the target scaling rarely binds. The return is smaller, but nothing is borrowed.

## The sources

- Asness, Frazzini and Pedersen (2012), reviewed in `docs/literature/leverage-aversion-risk-parity.md`.
- Harvey et al. (2018), reviewed in `docs/literature/impact-of-volatility-targeting.md`.
- `futures-risk-parity-vol-target`'s run.

## The exact rule

`futures-risk-parity-vol-target`'s rule with one value changed: `max_leverage: 1.0` in place of 2.0, and the strategy's `leverage` cap with it. Each week, ES, NQ, ZN and ZB are weighted inverse to their 60-day volatility at a gross of 1, and scaled down to 10% volatility when they would exceed it. `family: futures-risk-parity-vol-target`. Benchmark: 1/N of the four held long.

This removes the financing charge by not borrowing, not by fixing #1129. A real futures book could be levered without paying it. So this tests whether the charge was the cause, not what risk parity earns with leverage.

## The result expected, and what refutes it

Expected: financing near zero, a return before costs of about half the levered rule's, and a net Sharpe ratio of at least 0.35.

Refuted if the net Sharpe ratio is below 1/N's 0.35, or the deflated Sharpe ratio, over its family's trials, is below the harness's level.

## The result

The test: `scripts/backtest.py futures-risk-parity-unlevered`, on Yahoo's daily continuous ES, NQ, ZN and ZB futures from 2000-09-19 to 2026-12-02 (6,620 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.867 against the level 0.95, over its family's 2 trials (#1217). StepM doesn't reject a zero alpha.

| Metric | This revision, net | `futures-risk-parity-vol-target`, net | 1/N, from each listing | Buy and hold (ES and NQ only, #1184) |
| --- | --- | --- | --- | --- |
| A year | +1.7% | +0.4% | +2.2% | +5.2% |
| Volatility | 6.5% | 10.0% | | 21.4% |
| Sharpe ratio | +0.29 | +0.09 | +0.25 | +0.35 |
| Max drawdown | −22.7% | −33.6% | −41.6% | −69.9% |

Mean gross exposure was 98.0%. Costs came to 43.2% of capital, 46% of the Sharpe ratio before costs, against 72% for the levered rule. Nothing was borrowed, so no financing was charged.

**The thesis did not hold.** Its DSR is under the level, a stated refutation. It also named "1/N's 0.35" as the bar for the Sharpe ratio. That number was the table's buy-and-hold column, which holds only ES and NQ, as the run now warns (#1184). The true 1/N's Sharpe ratio is 0.25, and the rule beats it at 0.29, but it misses the bar the thesis wrote down.

**The financing was a large part of the old rule's failure.** Removing the borrowing lifted the net Sharpe ratio from 0.09 to 0.29, cut costs' share of it from 72% to 46%, and shrank the drawdown from −33.6% to −22.7%. So the 28% of capital the levered rule paid in financing, which a real futures book wouldn't pay (#1129), cost it most of its edge. What risk parity earns with leverage on futures awaits #1129.

## What it did without

- **Leverage without financing.** A real futures book can lever without borrowing cash. The harness can't yet (#1129).
- **Adjusted futures and quoted spreads.** The returns include Yahoo's roll jumps (#464), and futures' spreads are range-estimated (#1175).

## Literature issues opened

None. Its sources are reviewed already.

## Note, 2026-12-13: protocol version 10

From 2026-12-13 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio at each roll of a stated rule. The gap between two contract months is then no longer a return, and each roll pays two fills on its own bar. On the rerun, the Sharpe ratio is +0.50, against +0.29 before, and the DSR is 0.956, against 0.741. The verdict moves from "rejected" to "candidate".
