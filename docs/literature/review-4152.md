# The High-Volume Return Premium

## Citation

Simon Gervais, Ron Kaniel and Dan Mingelgrin, Journal of Finance 56, June 2001. [The High-Volume Return Premium](https://citeseerx.ist.psu.edu/document?doi=23141f15d605d1baa833a3a552913f9b266b7911&repid=rep1&type=pdf#page=1).

## Status

**Used.** The coin strategy cites this attention mechanism.

## Read

On 2026-12-31, AI read the PDF sample design, Figures 1–2 text and cost discussion. I did not reconstruct portfolios.

## Summary

**Claim.** Unusually active stocks subsequently outperform quiet stocks.

**Method.** The daily CRSP design ranks day 50 against the prior 49 sessions. The top and bottom five observations define the tails. The authors examine returns after 1, 10, 20, 50 and 100 days.

| Setting | Finding |
| --- | --- |
| August 1963 to December 1996 | 161 disjoint formation intervals |
| Cost illustration for small and medium firms | About 0.84% and 0.80% net per dollar long respectively |

## Where the claims go beyond the evidence

**Limits.** Those costs depend on execution assumptions. Overlapping outcomes at long horizons limit independent evidence. Volume also responds to news.

## Use in this repo

**Application.** `registry/strategies/crypto-high-volume-premium-monthly.yaml` ranks 14 coins by seven-day volume relative to 70 days and holds four. That adaptation uses a ratio instead of a percentile. Compare net returns with equal weights. Stock cost estimates cannot transfer to Coinbase.
