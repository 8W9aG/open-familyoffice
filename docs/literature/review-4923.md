# A Test of the Gambler’s Fallacy: Evidence from Pari-mutuel Games

## Citation

Dek Terrell. Journal of Risk and Uncertainty 8(3), 309–317, May 1994. [A Test of the Gambler’s Fallacy: Evidence from Pari-mutuel Games](https://ideas.repec.org/a/kap/jrisku/v8y1994i3p309-17.html).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the RePEc abstract and publication details only on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Bettors still avoid recent winners when their avoidance raises the payout.

**Method.** Terrell contrasts New Jersey’s pooled three-digit game with earlier evidence from Maryland’s fixed payout lottery.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Maryland winning fifty-cent bet | $250 regardless of popularity |
| New Jersey pooled payout | Avoidance persists but appears weaker |

## Where the claims go beyond the evidence

**Identification.** Different states can attract different bettors. The abstract supplies no randomized comparison or effect size. Football outcomes lack the lottery’s independence.

## Use in this repo

**Connection.** `registry/strategies/football-draw-streak.md` relies on odds. Bookmakers can absorb biased demand without moving fixed odds far enough to create value.

**Test.** Use `registry/datasets/football-data.yaml` to compare closing probabilities and realized draws after streaks. Match opponent strength and home advantage. Check net returns after the margin.
