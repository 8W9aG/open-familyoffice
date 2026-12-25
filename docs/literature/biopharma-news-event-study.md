# How news affects biopharma stock prices

## Citation

Joonhyuk Cho, Manish Singh, and Andrew W. Lo (MIT Laboratory for Financial Engineering). *How does news affect biopharma stock prices?: An event study*. *PLoS ONE*, 19(1): e0296927, published January 26, 2024. [DOI 10.1371/journal.pone.0296927](https://doi.org/10.1371/journal.pone.0296927). Raw data come from RavenPack News Analytics (RPNA 4.0) and CRSP via WRDS. Aggregated analysis CSV files appear in the paper's supporting information. Andrew W. Lo discloses biotech investments and advisory roles.

## Status

**used.** The Eli Lilly report ([LLY](../tickers/LLY.md)) cites this study on big-pharma news sensitivity. Large pharmaceutical stocks react strongly to general financial news alongside product news, while smaller biotech names show up to four times larger swings.

## Read

Read on 2026-12-25 directly from the open-access HTML article on PLOS ONE. The abstract, results text, figure captions, and conclusion came back verbatim. Image-only tables (Tables 1 to 4 and Supporting Information) did not parse as text. Only figures quoted in body text and Figure 2 appear below.

## Summary

- **Claim:** Acquisition announcements generate the highest positive abnormal returns in biopharma, whereas product-development halts and clinical setbacks generate the sharpest negative returns. Reaction magnitude falls with firm size, and big-pharma stocks respond to general financial news alongside clinical news.
- **Method:** Event study of 503,107 RavenPack news releases across 1,012 US biotechnology and pharmaceutical firms from 2000 to 2022 matched to CRSP daily returns. Abnormal returns come from three models (Fama-French five-factor, constant mean, and market model), filtered to categories with at least 10 events and 95% significance. Regressions test adjusted log market capitalization and a sub-industry indicator against abnormal return size.
- **Findings, as the source reports them:**

| Setting | Reported figure |
| --- | --- |
| Sample size (2000 to 2022) | 503,107 news releases, 1,012 companies |
| Negative product or clinical setback abnormal return | Up to −13% |
| Positive product or clinical news abnormal return | Up to +6% |
| Negative acquisition news abnormal return | About −1% |
| Biotech versus pharma abnormal return ratio (same category) | Up to 4x larger for biotech |
| Acquisition-acquiree correlation with log adjusted market cap | Pearson −0.43, Spearman −0.44 (p = 0.00) |

## Where the claims go beyond the evidence

- **Proprietary news taxonomy.** RavenPack RPNA 4.0 event tags are commercial and not reproducible from public feeds such as GDELT. Public feeds track keyword counts and emotion scores rather than structured corporate actions.
- **Asymmetry interpretation is post-hoc.** Attributing smaller positive reactions (+6%) versus negative setbacks (−13%) to market efficiency assumes pre-pricing of positive trials. The authors do not test implied option skew or analyst expectations.
- **Leakage evidence is descriptive.** Showing pre-event cumulative abnormal return drift for acquisitions and clinical trials does not distinguish illegal information leakage from public scientific conference chatter or competitor readouts.
- **No net-of-cost strategy test.** The paper measures event-day abnormal returns without simulating realistic entry timing, liquidity impact, or turnover costs.

## Use in this repo

- **Explains `LLY` earnings-day dominance.** Matches `docs/tickers/LLY.md`, where `LLY` moved an average 5.99% on Item 2.02 earnings days versus 1.37% on all other days since April 2022. Big pharma trades heavily on earnings, pricing, and guidance rather than clinical milestones alone.
- **Warns against GDELT emotion rules on drug makers.** Because `LLY` sells medicines for disease, GDELT sadness and fear scores reflect medical vocabulary rather than RavenPack-style corporate event categories. This aligns with the rejection of the `emotion-*` strategies in `backtests/` and [market-psychology](../../papers/market-psychology/README.md).
- **Supports cross-asset and peer rotation over news chasing.** Large-cap pharma event reactions are smaller and harder to time without paid feeds. Our `LLY` strategies therefore focus on trend, volatility scaling, and relative-strength rotation against pharma, biotech, and macro benchmarks.
