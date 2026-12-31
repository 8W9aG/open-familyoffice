# The VIX Premium

## Citation

Ing-Haw Cheng, Review of Financial Studies 32, January 2019, 180–227. [The VIX Premium](https://ideas.repec.org/a/oup/rfinst/v32y2019i1p180-227..html).

## Status

**Not applicable.** A spot-index ratio cannot recover Cheng’s premium.

## Read

On 2026-12-31, AI read the abstract, [appendix](https://inghawcheng.github.io/data/VIX_Premium_Appendix.pdf) and [code notes](https://github.com/inghawcheng/vixpremium). I could not establish a complete trial count or net execution costs.

## Summary

**Claim.** A rise in risk need not increase the expected profit from selling volatility.

**Method.** Subtract a real-time estimate of future spot VIX from the matching futures price. Compare forecasts across autoregressive models with realised futures returns. The author warns that the Python port differs from Stata.

| Setting | Finding |
| --- | --- |
| Appendix A.6, March 2004 to November 2015 | Extended forecasts show little immediate rise in the premium |
| One to five months from November 2006, A.8 | First component explains 96%, second 3.5% |

## Where the claims go beyond the evidence

**Limits.** Curve slope combines expected spot changes with compensation. A high first component share does not identify either term. SPX option hedges in A.18 do not establish VIX call performance.

## Use in this repo

**Application.** `registry/strategies/vix-calls-when-curve-flat.yaml` compares VIXCLS and VXVCLS against a 252-day history. Its payoff also depends on strike and time decay. Use November 2015 only for the appendix comparison in #1342. Do not assign a common end to every experiment.
