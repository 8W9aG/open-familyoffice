# A Zoo of Factors or a Zoo of Choices? A Robustness Perspective

## Citation

Martin Lettau (Berkeley, CEPR and NBER) and Markus Pelger (Stanford). Written 27 October 2026. [SSRN preprint](https://doi.org/10.2139/ssrn.7814418). [A Zoo of Factors or a Zoo of Choices? A Robustness Perspective](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7814418).

## Status

**planned**. #5055 will audit the effect of competing research specifications.

## Read

On 2026-12-31, AI read the Crossref abstract and SSRN citation. SSRN blocked the full survey, including tables and references. This provisional assessment cannot recover quantitative comparisons from those sections.

## Summary

The authors connect portfolio sorts, test assets and factor models through a stochastic discount factor. They classify construction decisions and review evidence for estimating pricing information in directions with small variance. A variance ranking can miss a direction with a high Sharpe ratio.

| Setting | Finding |
| --- | --- |
| Four construction decisions | Characteristic projection, objective, test assets and evaluation standard |
| Four sources of fragility | Multiple testing, construction choices, decay after publication and missing data |

## Where the claims go beyond the evidence

**Magnitude remains unknown.** The abstract does not decompose losses among the four sources. It gives no executable portfolio rule, transaction costs, uncertainty intervals or evidence that a low-variance factor survives turnover. A high Sharpe estimate alone does not establish capacity.

## Use in this repo

**Freeze the sort.** Before testing an S&P 100 signal, record universe membership, breakpoints, tie handling, missing-value policy, weights and rebalance dates. Compare alternative breakpoints (#2874) on the same dates and separate returns after publication (#3395).

**Count the alternatives.** `open_familyoffice/evaluation/trials.py` records design choices. Record each changed definition in the same family. Compare a variance-based baseline with a return-aware fit on untouched dates before interpreting a weak factor as an edge.
