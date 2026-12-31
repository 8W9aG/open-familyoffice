# Artificial Intelligence and Firm Exposure

## Citation

Xindi He, Alex Hsu, Andrea Tamoni and Yiyang Zhang. Issue #5021 dates the paper to 17 December 2026. The indexed record reports no funder. [SSRN preprint](https://doi.org/10.2139/ssrn.7834618). [Artificial Intelligence and Firm Exposure](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7834618).

## Status

**planned**. #5056 will compare holdings and textual exposures under common size and industry controls.

## Read

On 2026-12-31, AI read indexed excerpts of the authors’ SSRN abstract. The full paper and appendix were inaccessible. This provisional assessment omits the training algorithm, sample dates and portfolio estimates.

## Summary

The authors infer AI exposure from the holdings of thematic funds. They compare this measure with company descriptions in annual filings. The decomposition distinguishes economic roles from management’s own descriptions of AI activity.

| Setting | Finding |
| --- | --- |
| ETF holdings | Asset representations produce a company-level exposure rank |
| 10-K comparison | The component outside the filing explanation has the strongest valuation association. Management claims lack a significant return premium |

## Where the claims go beyond the evidence

**Holdings can encode size.** Large technology firms can occur together across funds for reasons unrelated to their AI business. Without sample dates and constituent contributions, the number of independent evaluation years and dependence on individual leaders remain unknown.

**Timing remains unresolved.** A current list of thematic funds can omit closures. A historical portfolio requires each fund’s publication date and the training window of its representations.

## Use in this repo

**Separate fund and manager holdings.** `registry/datasets/sec-13f.yaml` reports institutional managers. A fund-level network needs a separate dated ETF holdings archive. Compare with the filing features in `registry/datasets/sec-text.yaml` using their actual acceptance dates.

**Test concentration first.** Compare scores within size and industry groups. Repeat without Nvidia, Microsoft and Broadcom and hold out entire fund families as in #4723. Test firms outside the funds separately. Record each comparison before checking later returns.
