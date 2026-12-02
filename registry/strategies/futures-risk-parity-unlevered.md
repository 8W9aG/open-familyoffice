# Futures risk parity with volatility targeting, unlevered

Draw `draw-1202092112`: a revise draw for `futures-risk-parity-vol-target` (weekly, futures). `futures-risk-parity-vol-target` stays published unchanged. This thesis was written before any test.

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
