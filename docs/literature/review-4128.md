# Replications and Specification Range Analyses with Selectively Blinded AI Agents

## Citation

Philipp Klotz, Sebastian Kranz, Simon Maier, Alexander Rieber and Dennis Steinle, Ulm University. The authors promise logs and analyses after publication. Preprint, [arXiv 2612.38654v1](https://arxiv.org/pdf/2612.38654v1), 23 Dec 2026. [Replications and Specification Range Analyses with Selectively Blinded AI Agents](https://arxiv.org/abs/2612.38654v1).

## Status

**planned**. #5055 will audit selections made after trying alternative specifications.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on study selection, role prompts, experiments, sensitivity checks and data access. It did not rerun the study or inspect every figure.

## Summary

Claude Opus 4.8 receives a hypothesis and a description of the data. In each session it first chooses a neutral analysis. It then searches for supporting and contrary specifications. Other agents judge anonymized analyses. The authors cluster uncertainty by study and repeat a subset with other models.

| Setting | Finding |
| --- | --- |
| 166 studies, five sessions each | At 5%, published findings reach significance 92% of the time, neutral analyses 68% and supporting analyses 96% |
| At 0.1% | Published 39%, neutral 37% |
| Contrary searches | Significant reversal in 19%. Reusing the neutral sample roughly halves that share |
| 53 studies, three other models | Rank correlations of median neutral Z statistics from 0.85 to 0.86 |

## Where the claims go beyond the evidence

**Information and anchoring move together.** Giving agents the article shifts results toward the published estimate. It also supplies legitimate information about measurement. The authors cannot separate these explanations.

**The contrary search has an objective.** It tries to erase significance. A reversal on the same sample is stronger evidence of sensitivity than a wider interval after dropping observations.

## Use in this repo

**Blind a second implementation.** Give one agent the economic hypothesis and dated data only. Give another the full paper. Freeze both rules before comparing net returns on a fresh period. Count both in `open_familyoffice/evaluation/trials.py`.

**Preserve the range.** Parameter sweeps vary settings within a rule. This exercise also varies exclusions, signal construction and benchmarks. Report sign changes on common dates. A reversal raises a question about specification choice, without changing the verdict automatically.
