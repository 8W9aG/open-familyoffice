## The draw

Draw `draw-1212093608`: a revise draw for a portfolio in the futures market at the weekly horizon, on `shrunk-min-variance`. This thesis is committed before any test.

This is the second trial in the family of `shrunk-min-variance`. A portfolio spec can't name its family yet (#1554), so the harness counts 1 trial, not 2.

## What failed in the last trial

`shrunk-min-variance` holds six multi-asset strategies with long-only Ledoit-Wolf shrunk minimum-variance weights over 120 bars. Its risk claim held: it had the lowest volatility and drawdown of the three portfolios on its pool. Its Sharpe claim failed. It earned a Sharpe ratio of +0.42 over cash against +0.60 for `1/N` of the same six, and it failed StepM and the excess after costs and tax. Its write-up gives the cause: minimum variance put the most weight on `bond-risk-premia`, the sleeve with the lowest volatility and also a low return (+1.9% a year alone). A minimum-variance rule reads no means. So a sleeve that is quiet because it earns little takes the capital from sleeves that earn more. The write-up also found, from the `#596` climb, that pruning weak sleeves mattered more than the weighting rule.

## The claim

A long-only shrunk minimum-variance portfolio of three weekly futures strategies, each from a different family and each with a recorded Sharpe ratio over cash of at least +0.10, has a higher Sharpe ratio over cash than its best member alone (+0.55).

## The mechanism

This revision changes the pool and keeps the weighting rule and its window. It addresses the cause in two ways:

1. **No weak, quiet sleeve.** A sleeve enters only if its own record has a Sharpe ratio over cash of at least +0.10. The weekly futures sleeve that most resembles `bond-risk-premia`, `copper-gold-treasuries-band` (Treasury-note timing, drawdown 11%, Sharpe +0.07), is out by this rule. So minimum variance can't put the capital in a sleeve that earns almost nothing.
2. **Sleeves that are often in bills.** Two of the three sleeves hold equity futures only part of the time, and bills otherwise. The harness gives a sleeve in bills weight 0. So when the two equity gates are closed, the risk-parity sleeve holds all the capital. When a gate is open, minimum variance reads the correlation between the gated equity sleeve and the risk-parity sleeve, which holds ES and NQ too, and shrinks the overlap.

Who loses: the two gated sleeves earn a fear premium (after a VIX spike, Banerjee, Doran and Peterson 2007, and Giot 2005) and a sentiment premium (Wang 2003), paid by the sellers in those weeks. The risk-parity sleeve earns the premia of stocks, bonds, gold and copper with balanced risk (Asness, Frazzini and Pedersen 2012). The portfolio adds no premium of its own. Its claim is only that the three combine with less risk than the best of them.

## The sources

- The first trial's write-up, `registry/portfolios/shrunk-min-variance.md`, and its literature: Ledoit and Wolf (2004) (`docs/literature/honey-shrunk-covariance.md`), Jagannathan and Ma (2003) (`docs/literature/jagannathan-ma-constraints.md`) and Clarke, de Silva and Thorley (2006) (`docs/literature/minimum-variance-us-equity.md`). These are method sources, with no sample end that bears on this pool, so no after-source date is set.
- The members' own write-ups for their sources.

## A selection to declare

I chose the three sleeves with their results known on this same sample. Before I chose, I read the recorded Sharpe ratios over cash of the 22 weekly strategies in the registry that trade futures. The rule was: one member per family, the member with the highest recorded Sharpe ratio, kept if that is at least +0.10. Three families pass:

| Sleeve | Family | Sharpe over cash (own record) |
| --- | --- | ---: |
| `futures-risk-parity-commodities-vol-target` | `futures-risk-parity-vol-target` | +0.55 |
| `es-speculator-sentiment` | (its own) | +0.13 |
| `index-futures-vix-spike` | `index-futures-vix-spike` | +0.12 |

In the risk-parity family, `futures-risk-parity-commodities` also shows +0.55, but its unrounded value is lower (0.544 against 0.550), so the rule takes the volatility-targeted member. The next sleeve below the line is `index-futures-vix-fade` at +0.08, of a family already in the pool, then `copper-gold-treasuries-band` at +0.07. So this test is not out of sample. The members' DSRs and this portfolio's DSR are too generous.

## What the dependency graph says

The tickers are ES, NQ, ZN, ZB, GC and HG. `docs/tickers/NQ.md`, section 4, says that the latest build has no usable edge for NQ. ES has no report. The portfolio uses no graph edge.

## The exact rule

- `weighting: shrunk_min_variance`, `window: 120` (the last 120 bars of each sleeve's book returns), as in the first trial.
- Members: `futures-risk-parity-commodities-vol-target`, `es-speculator-sentiment`, `index-futures-vix-spike`.
- A sleeve in bills has weight 0. If no sleeve has a position, the weights are equal.
- The harness's default venue, costs and tax.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash from +0.45 to +0.60, with a drawdown at or below the risk-parity sleeve's 30%. The risk-parity sleeve holds the capital in most weeks, so the portfolio will track it closely. The gated sleeves add return in the weeks after a sell-off, when they are open, but those are also weeks of high volatility, so minimum variance gives them little weight.

Refuted if the Sharpe ratio over cash is at or below +0.55, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and it passes StepM and the excess after costs and tax.
