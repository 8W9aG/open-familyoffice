# Does It Pay to Invest in Art? A Selection-Corrected Returns Perspective

## Citation

Arthur Korteweg, Roman Kräussl and Patrick Verwijmeren, Review of Financial Studies 2016. [Does It Pay to Invest in Art? A Selection-Corrected Returns Perspective](https://www.aeaweb.org/conference/2016/retrieve.php?pdfid=20561&tk=KtNiTaab#page=1). [DOI](https://doi.org/10.1093/rfs/hhv062).

## Status

**Not applicable.** Too few Masterworks exits support a comparable selection equation.

## Read

On 2026-12-31, AI read the conference PDF abstract, selection equation and performance comparison. I did not reproduce the latent price estimates.

## Summary

**Claim.** Paintings with large gains or losses return to auction at different rates. Ignoring that decision overstates performance.

**Method.** Jointly estimate a repeat-sales index and a latent sale decision with artist, painting and economic controls. The probability of sale follows an asymmetric V against returns.

| Setting | Finding |
| --- | --- |
| 32,928 repeat-sale paintings, 1960–2013 | Annual index return falls from 8.7% to 6.3% after correction |
| Annual Sharpe ratio | 0.27 before versus 0.11 after |

## Where the claims go beyond the evidence

**Limits.** The adjustment depends on assumptions about prices between sales. The model cannot independently establish the liquidation value of an unsold work.

## Use in this repo

**Application.** `docs/analyses/masterworks.md` records 36 exits among 556 paintings. Sold works earned 14.1% annually versus 0.6% across all offerings with unsold positions at cost. Keep cost, stated value and haircut scenarios. Treat each issuer mark as a noisy observation. A mechanical subtraction of 2.4 percentage points would assume identical selection.
