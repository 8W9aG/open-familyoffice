# Expectations and Exchange Rate Dynamics

## Citation

Rudiger Dornbusch, Journal of Political Economy 84, 1 December 1976. [Expectations and Exchange Rate Dynamics](https://www.journals.uchicago.edu/doi/pdf/10.1086/260506).

## Status

**Not applicable.** The model lacks a dated mapping from M2 growth to a surprise.

## Read

On 2026-12-31, AI read the journal abstract and [paper](https://users.ssc.wisc.edu/~cengel/IMF/DornbuschJPE1976.pdf), including equations 16–17 and the output response.

## Summary

**Claim.** A currency can depreciate beyond its eventual level because asset prices adjust before goods prices.

**Method.** The model combines mobile capital, consistent expectations and sluggish goods prices. After a monetary expansion, a lower domestic interest rate requires expected appreciation.

| Setting | Finding |
| --- | --- |
| Sticky prices and fixed output | Initial depreciation can exceed the permanent change |
| Responsive output | The initial depreciation can shrink and interest rates can even rise |

## Where the claims go beyond the evidence

**Limits.** The result depends on the response of output and the information already in prices. The model estimates no horizon for trading after a data release.

## Use in this repo

**Application.** Selling dollars in `registry/strategies/fx-dollar-money-growth.yaml` after the initial jump can oppose the predicted recovery. Distinguish the surprise from later drift using announcement times and prior expectations. Compare the delayed response in #4265.
