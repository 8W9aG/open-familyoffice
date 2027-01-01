# Art as an Investment and the Underperformance of Masterpieces

## Citation

Jianping Mei and Michael Moses, American Economic Review 92, 2002. [Art as an Investment and the Underperformance of Masterpieces](https://people.stern.nyu.edu/wgreene/entertainmentandmedia/Mei-Moses.pdf#page=1). [DOI](https://doi.org/10.1257/000282802762024719).

## Status

**Not applicable.** The result cannot identify a tradable Masterworks price cutoff.

## Read

On 2026-12-31, AI read the author PDF sample construction and return comparisons. I did not examine original auction catalogues.

## Summary

**Claim.** Expensive paintings tend to lag the repeat-sales index.

**Method.** Trace earlier public purchases from the provenance of paintings sold at Christie’s and Sotheby’s in 1950–2000. Estimate annual changes from sale pairs for the same object.

| Setting | Finding |
| --- | --- |
| 4,896 price pairs, 1875–2000 | Art trails US shares and beats fixed income in the sample |
| High purchase prices | Lower subsequent performance relative to the art index |

## Where the claims go beyond the evidence

**Limits.** Failed auctions and works that never return provide no pair. A single painting can supply several pairs. An unusually high first price can also induce apparent reversal.

## Use in this repo

**Application.** Sort `masterworks-edgar` offerings by initial `artwork_cost` within year. Compare sale rates before returns and retain unsold works under all three marks in `docs/analyses/masterworks.md`. With 36 exits, a costly sale can dominate a group. Compare selection in #4508.
