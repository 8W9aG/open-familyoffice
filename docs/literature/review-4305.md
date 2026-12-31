# The Purchasing Power Parity Puzzle

## Citation

Kenneth Rogoff, Journal of Economic Literature 34, June 1996, 647–668. [The Purchasing Power Parity Puzzle](https://www.sfu.ca/~kkasa/rogoff96.pdf).

## Status

**Used.** The strategy borrows the speed of adjustment as a modelling assumption.

## Read

On 2026-12-31, AI read the review’s introduction and long series and panel evidence. I did not reconstruct national price indices.

## Summary

**Claim.** Real exchange rates fluctuate sharply yet return slowly toward purchasing power parity.

**Method.** Rogoff compares long bilateral histories, panels and evidence across monetary regimes.

| Setting | Finding |
| --- | --- |
| Typical real deviation | Half-life of three to five years |
| Long sterling series | 4.7 years against the dollar and 2.5 against the franc |

## Where the claims go beyond the evidence

**Limits.** The author warns that mixing fixed and floating observations changes volatility. The paper predates the post-2002 sample and cannot validate the same speed for seven recent pairs.

## Use in this repo

**Application.** `registry/strategies/fx-g10-value-expected-return.yaml` assumes 15% annual reversal over a nominal 1,260-bar window. A three to five year half-life implies about 13–21% annual decay under constant proportional adjustment. Deflate both currencies with dated price indices before testing that assumption.
