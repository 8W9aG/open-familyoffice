# Real Returns, Misleading Lessons — Experience Mirage in Financial LLM Agents

## Citation

Yuxuan Zhao and Sijia Chen, Hong Kong University of Science and Technology (Guangzhou). [Code and results](https://github.com/AgenticFinLab/Experience-Mirage). Preprint, [arXiv 2612.45911v1](https://arxiv.org/pdf/2612.45911v1), 29 Dec 2026. [Real Returns, Misleading Lessons — Experience Mirage in Financial LLM Agents](https://arxiv.org/abs/2612.45911v1).

## Status

**planned**. #5055 will compare decisions under memory and no-memory controls.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on memory construction, rolling tests, interventions and limitations. It did not rerun the study or inspect every figure.

## Summary

Agents record either realized returns or incremental performance against a reference such as keeping prior holdings. The authors test whether memories improve the next decision. They vary six memory methods across PortBench, S&P 500 stocks and 49 industry portfolios. GLM-5.3-Flash, Hy3 and Doubao-Seed-2.0-Pro run at temperature zero.

| Setting | Finding |
| --- | --- |
| 2022–25 | 48 monthly decisions |
| Records where both absolute magnitudes reach 50 basis points | Return and contribution have opposite signs in 52.2–59.2% of cases |
| Contribution feedback versus outcome feedback | Improvement in 18 of 36 comparisons, mean +0.85 percentage points, range −35.66 to +40.01 |
| Selection experiment | All 18 local intervals include zero |

## Where the claims go beyond the evidence

**Power remains limited.** The methods share market dates. Intervals spanning zero leave harmful and useful effects unresolved. Accurate decisions in controlled examples do not guarantee that the same retrieval rule works in markets.

**Input dates cannot certify training data.** The authors flag fixed panels and possible pretraining overlap. The model references date from 2026. I could not establish a training cutoff excluding 2022–25 for any of the three models.

## Use in this repo

**Record a hold comparison.** Alongside the benchmark and time in market, price the unchanged portfolio over each rebalance interval. Include distributions, idle cash and incremental costs. An invested fraction alone cannot identify the contribution of a trade.

**Separate research memory.** Agents here reuse experimental results when proposing rules. They do not face the same monthly allocation task. Compare proposals with and without prior reports on fresh data and preserve both sets in `open_familyoffice/evaluation/trials.py`.
