# CompanySim — Beyond Industry Taxonomies with Open Embeddings for Comparable-Company Retrieval

## Citation

Sebastian Erhardt, no institutional affiliation in the byline. Preprint, [arXiv 2612.46667v1](https://arxiv.org/pdf/2612.46667v1), 29 Dec 2026. [CompanySim — Beyond Industry Taxonomies with Open Embeddings for Comparable-Company Retrieval](https://arxiv.org/abs/2612.46667v1).

## Status

**planned**. #5056 will compare dated textual peers with industry matches.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on peer labels, market tests, limitations and release terms. It also checked public GitHub and Hugging Face search results. It did not rerun the study or inspect every figure.

## Summary

CompanySim tunes an eight-billion-parameter encoder on compensation peers, bilingual descriptions and industry labels. It compares retrieved companies with board selections and merger advisers’ choices. It also studies factor-adjusted monthly returns, common owners and valuation multiples. Industry-only training improves classification but hurts cross-industry comparisons.

| Setting | Finding |
| --- | --- |
| Four-digit SIC boundaries | 66.5% of compensation peers and 56.4% of merger peers cross industries |
| Held-out US companies | Compensation peer NDCG at ten rises from 21.9% to 35.5% |
| Monthly return panel | 3,682 of 5,724 filers have enough data. No delisting returns |
| Merger evaluation | 120 manually checked targets |

## Where the claims go beyond the evidence

**Same-month fit cannot establish a lead.** Returns can move together without either predicting the other. Omitting exits can inflate similarity among survivors. Fiscal 2020 filings appear in 2021 and later training labels can leak future relationships.

**Availability remains uncertain.** The paper proposes OpenMDW 1.1 for the main adapter and Apache 2.0 for the Qwen adapter and code. Upstream terms apply to source data. I could not check public weights, manifests or peer lists. The preprint date alone cannot start a live test.

## Use in this repo

**Start with dated disclosures.** `registry/datasets/sec-text.yaml` extracts 10-K, 10-Q and S-1 sections. It provides no DEF 14A peer table. Coverage of extracted proxy peer lists is therefore zero through that route. Actual S&P 100 disclosure coverage needs a filing audit.

**Freeze the model first.** Start after the latest of artifact availability, training cutoff and input acceptance. That date remains unknown. Compare dated proxy peers, SIC and frozen embeddings using later returns, including delistings. Count missing firms by year.
