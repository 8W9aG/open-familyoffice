# Foundation Models for Quantitative Finance — A Survey of Methods, Applications, and Open Problems

## Citation

Andrew Hornback (Georgia Tech) and Steven L. Heston (Maryland). SSRN records 24 December 2026 as the writing date. Issue #4974 uses 28 December. [SSRN preprint](https://doi.org/10.2139/ssrn.7865040). [Foundation Models for Quantitative Finance — A Survey of Methods, Applications, and Open Problems](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7865040).

## Status

**planned**. #5055 will compare learned forecasts with simpler controls.

## Read

On 2026-12-31, AI read the Crossref abstract and indexed SSRN description. The full survey and bibliography were inaccessible. This provisional assessment cannot check individual studies from the bibliography.

## Summary

The authors classify foundation models independently from the evidence supporting them. Their survey spans forecasting, pricing, portfolio decisions, execution, simulation and risk. They emphasize the constraints that distinguish finance from general prediction tasks.

| Setting | Finding |
| --- | --- |
| Six classification axes | Inputs, architecture, pretraining and adaptation, financial task, computational role, constraints and decision authority |
| Model families | Language, time series, multimodal, generative and agentic systems |

## Where the claims go beyond the evidence

**A taxonomy cannot rank strategies.** The abstract gives no comparable returns after costs for Chronos, TimesFM, Moirai or a linear control. It cannot identify an empirical winner or establish that a forecasting improvement survives implementation.

**Evidence must follow the decision.** Predicting a price, choosing a position and placing an order each require different tests. A correct output at one stage cannot certify later actions.

## Use in this repo

**Record authority explicitly.** Distinguish an agent proposing a hypothesis from one producing a signal or controlling a trade. `open_familyoffice/evaluation/trials.py` records the tested choices. Store model and input dates with them. Keep numerical checks outside the prompt as in #4869.

**Use matched baselines.** Compare frozen predictions with a lagged linear model and a no-change forecast on identical data. Apply one execution policy to all three. Compare with #4989 only after matching frequency, costs and compute. The abstract alone supports no new citation-specific ticket.
