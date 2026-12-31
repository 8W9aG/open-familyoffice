# Agentic Asset Pricing

## Citation

Xiaowei Ding (Nanjing), Kay Giesecke, Yingjian Pan and Markus Pelger (Stanford). Written 12 December 2026. [SSRN preprint](https://doi.org/10.2139/ssrn.7831418). [Agentic Asset Pricing](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7831418).

## Status

**planned**. #5055 will audit selection and model timing against later data.

## Read

On 2026-12-31, AI read the Crossref abstract and the indexed SSRN citation. SSRN blocked the full paper. This provisional assessment excludes the proofs, simulation tables and predictor definitions.

## Summary

The authors divide research into unrestricted exploration up to a model cutoff, registration and evaluation on later data. They update evidence as betting wealth and apply a closure principle across candidates. Simulations contrast this design with adjustments that count only reported discoveries.

| Setting | Finding |
| --- | --- |
| US equity application | The authors report 46 certified machine-generated predictors |
| Training-period replay | Models recall historical returns. Giving them later data increases the fraction passing the strictest test |

## Where the claims go beyond the evidence

**Registration controls information.** The abstract does not supply an estimate of how many abandoned attempts occurred. It cannot justify plugging 46 into a trial penalty. It gives no holdout length, power calculation, cost or tax schedule. The individual predictors need the full paper.

**Cutoff dates need verification.** An updated model or retrieval store might include later observations even when the original training date looks safe.

## Use in this repo

**Preserve the full search.** `open_familyoffice/evaluation/trials.py` records executed trials including rejections. Save abandoned proposals and model versions separately. Do not treat unexecuted ideas as measured returns.

**Reserve a fresh interval.** Freeze the complete candidate set before exposing later returns. Compare null discoveries with existing deflated Sharpe checks in `docs/soundness.md`. `docs/literature/llm-strategy-honest-evaluation.md` explains how a common evaluation entry point helps count trials. No change to the verdict follows from the abstract.
