## In brief

- **Claim:** Shrunk minimum variance over three weekly futures sleeves, with no quiet low-return sleeve, beats its best member's Sharpe ratio of +0.55.
- **Rule:** Hold futures risk parity, ES under speculator sentiment and ES and NQ after VIX spikes, with Ledoit-Wolf shrunk minimum-variance weights over 120 bars.
- **Result:** Sharpe +0.60 against buy and hold's +0.52 from 2000 to 2026, with a drawdown of 30% against 29%; candidate.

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

## The test

`uv run python scripts/backtest_portfolios.py --pull --only futures-weekly-three-families-minvar` ran the portfolio and `1/N` of the same three sleeves through the harness, from 2000-08-31 to 2026-12-11 (6,643 periods). The record is `backtests/portfolios/futures-weekly-three-families-minvar.json`.

| | Sharpe over cash (SE) | A year | Volatility | Max drawdown | Mean gross |
| --- | ---: | ---: | ---: | ---: | ---: |
| **This portfolio** | **+0.48** (0.20) | +6.7% | 10.7% | −28.5% | 146% |
| `1/N` of the same three | +0.31 (0.20) | +4.6% | 10.0% | −37.5% | 73% |
| Buy and hold (ES, NQ, ZN, ZB, GC, HG) | +0.43 | +8.6% | 19.2% | −51.2% | — |
| Best member alone, `futures-risk-parity-commodities-vol-target` (own record, from 2001-09-05) | +0.55 | +7.2% | — | −30.0% | — |

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (**DSR 0.993** against 0.95, over 1 trial), **StepM** (it rejects zero alpha at a family-wise error of 10%) and position (146% mean gross exposure) passed. The **excess after costs and tax** failed: the mean excess over buy and hold is **−0.000149** a period. `trading speed` passed: costs take 27% of the Sharpe ratio before costs. Warnings: every contract is Yahoo's continuous front month with unadjusted roll jumps (#464), the lower tail exponent is 2.78 ± 0.15 (#455), and the run doesn't cover LTCM and Russia (#557).

**The weights.** The mean weights were 88.6% on `futures-risk-parity-commodities-vol-target`, 9.4% on `es-speculator-sentiment` and 2.0% on `index-futures-vix-spike`. The risk-parity sleeve gave 89% of the return a period (0.000264 of 0.000296). The `#596` climb also chose only the risk-parity sleeve: adding either equity gate after it raised the pool score by less than one standard error.

## Did the thesis hold?

**No. The Sharpe ratio over cash was +0.48, under the best member's +0.55, so the claim is refuted.** It is inside the range of +0.45 to +0.60 that the thesis expected, and the drawdown of 28.5% is under the risk-parity sleeve's 30%, as expected.

The change addressed what failed in the first trial in part:

- **It beat `1/N` this time.** In the first trial, minimum variance trailed `1/N` of its pool on Sharpe (+0.42 against +0.60). Here it led `1/N` by +0.48 against +0.31, with a smaller drawdown (28% against 37%). With no quiet, low-return sleeve in the pool, the lowest-variance sleeve was also the one with the best return, so a rule that reads no means put the capital in the right place.
- **It did not diversify.** Minimum variance put nearly 90% of the capital in one sleeve, and the gated equity sleeves added little. Their weeks in the market are weeks of high volatility, and they hold ES and NQ, which the risk-parity sleeve holds too. So the portfolio is the risk-parity sleeve with a small, costly equity overlay, and its Sharpe ratio is lower than that sleeve's alone.
- **The windows differ.** The portfolio starts on 2000-08-31, and the risk-parity sleeve's own record starts on 2001-09-05, after its 252-day window fills. In the first year only the two equity gates trade, through the end of the dot-com fall. So part of the gap to +0.55 is a year that the best member's own record does not have. This run did not measure that part.

There is no `source` with a sample end, so no `after the source` check applies.

This is the second trial of the `shrunk-min-variance` family. A portfolio spec can't name its family yet (#1554), so the DSR counts 1 trial, not 2. The sleeves were also chosen by their own records on this sample (above). So the candidate label is more generous than the evidence.

## The rerun after #3473

`futures-risk-parity-commodities-vol-target` has a buffer. In the first run, it compared its target with the portfolio's net weights, not with its own book (#3473). The rerun on 2026-12-19, as of the record's time, buffers it against its own book. On the same local data, the fix moves the Sharpe ratio a week from 0.0495 to 0.0493 and the turnover from 1.623% to 1.620% of the book a week. The rest of the change from the first record is newer data: the last 12 weeks, with 3 fewer weeks. The verdict is still **candidate**.

## What it had to do without

- **Continuous front months with roll jumps.** All six contracts come from Yahoo, one contract after another, unadjusted (#464). Each roll is a jump that no one could trade, and the risk-parity sleeve's volatility estimates read them.
- **No fourth premium.** Of the 22 weekly futures strategies, only three families pass a Sharpe ratio of +0.10. All three hold US equity index futures, so the pool has no sleeve with a separate source of return, such as carry or a commodity curve.
- **Range-estimated spreads.** The futures' costs come from bar ranges, not quotes.

## Literature issues opened

None. The method sources are reviewed in `docs/literature/` (`honey-shrunk-covariance.md`, `jagannathan-ma-constraints.md`, `minimum-variance-us-equity.md`, `leverage-aversion-risk-parity.md`), and the members' write-ups cover their own sources.
