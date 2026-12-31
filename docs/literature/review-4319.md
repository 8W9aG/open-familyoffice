# Facts and Fantasies about Commodity Futures Ten Years Later

## Citation

Geetesh Bhardwaj, Gary Gorton and K. Geert Rouwenhorst, NBER working paper 21243, June 2015. [Facts and Fantasies about Commodity Futures Ten Years Later](https://www.nber.org/system/files/working_papers/w21243/w21243.pdf#page=2).

## Status

**Used.** The short commodity thesis draws on the arithmetic comparison.

## Read

On 2026-12-31, AI read the PDF return tables, oil example, rebalancing comparisons and basis discussion. I did not reconstruct individual curves.

## Summary

**Claim.** The equal-weighted commodity portfolio still earned a positive premium in the next decade.

**Method.** Extend the original series through December 2014. Compare spot and collateralised futures returns, alternative rebalancing frequencies and the share of contracts in backwardation.

| Setting | Finding |
| --- | --- |
| 2005–14 annual premium | 3.67% versus 5.23% in the earlier sample |
| Arithmetic annual spot and futures averages | 9.42% versus 5.09% |
| Monthly share in backwardation | 26% after 2004 versus 37% before |

## Where the claims go beyond the evidence

**Limits.** The oil example does not allocate the 4.33 percentage point gap across sectors. Rebalancing also changes it. The aggregate series gives neither annual persistence by contract nor the link to trailing momentum.

## Use in this repo

**Application.** `registry/strategies/time-series-momentum-commodities-long-short.yaml` uses a 252-bar signal. Its short side needs negative tradable returns, even when futures trail spot. Compare dated near and next contracts by sector before attributing fund returns to carry. See `docs/literature/commodity-futures-facts.md`.
