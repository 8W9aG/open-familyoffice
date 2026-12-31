# Similar Returns, Similar Holdings? A Partial Membership Approach to Comparing Mutual Funds

## Citation

Sonya Lakhani, University of Pretoria, and Jared N. Lakhani, affiliation unspecified. Preprint, [arXiv 2612.41277v1](https://arxiv.org/pdf/2612.41277v1), 24 Dec 2026. [Similar Returns, Similar Holdings? A Partial Membership Approach to Comparing Mutual Funds](https://arxiv.org/abs/2612.41277v1).

## Status

**planned**. #5056 will test return-based peer definitions against dated holdings.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on model fitting, family splits, portfolio comparisons and appendix tables. It did not rerun the study or inspect every figure.

## Summary

The authors fit latent return patterns with Gaussian errors and scaled Dirichlet weights. They use Markov chain Monte Carlo and rank peers by shared membership. Later SEC N-PORT holdings measure overlap by security or by size and industry. Each pair needs 80% usable stock value per fund. Overlap sums shared weights across CUSIPs or size and industry cells. They compare ETF style weights, fitted and raw return distances, return correlation and residual correlation.

| Setting | Finding |
| --- | --- |
| 326 US portfolios from 34 families | Select peers in December 2024 and December 2025. Evaluate in 2025 Q1–Q2 and 2026 Q1 |
| Marginal WAIC over 2–15 patterns | Eleven for the first selection and eight for the second |
| Held-out families, size and industry | Correct ordering of 68.4–71.4% versus 63.7–66.0% for long-only Sharpe weights |
| 2025 Q1, held-out regression | Adding membership cuts root mean square error from 19.90 to 18.90 percentage points |

## Where the claims go beyond the evidence

**Ranking differs from portfolio diversification.** Return correlation yields the lowest concentration in ten of eighteen held-out comparisons. The spline extension sometimes worsens prediction. Shared funds make pairwise observations dependent. Three quarters cannot establish reliable economic gains.

**Comparators leave gaps.** The main comparison does not directly test PCA, hierarchical risk parity or raw-vector cosine similarity. Centered cosine and correlation coincide when the vectors use identical dates.

## Use in this repo

**Use overlap as a diagnostic.** Compare ETF peers using only reports public at the decision date. Test against later holdings and resample entire families. `registry/datasets/sec-13f.yaml` tracks manager disclosures. Fund-level N-PORT data require separate coverage.

**Separate prediction from similarity.** A symmetric overlap score cannot establish a directed edge in `open_familyoffice/graph/graph.py`. Test strategy redundancy on later returns before changing weights.
