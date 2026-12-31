# The Only Edge Was Memorized in Training — LLM Trading Agents Around Earnings and Bad News

## Citation

Jackson Wang. The byline gives no affiliation. [Benchmark](https://github.com/jackson-cmd/risk-aware-trading-agents). Preprint, [arXiv 2611.22177v1](https://arxiv.org/pdf/2611.22177v1), 17 Nov 2026. [The Only Edge Was Memorized in Training — LLM Trading Agents Around Earnings and Bad News](https://arxiv.org/abs/2611.22177v1).

## Status

**planned**. #5055 will pair named and anonymous decisions across model cutoffs.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on event definitions, execution, cutoff tests and results. It did not rerun the study or inspect every figure.

## Summary

Five models from four providers see data through the decision close for 56 US stocks. The study compares staged calls, single calls, logistic regression, buying every event and abstention. It masks identity and separately asks for direction from ticker and dates alone. Earnings positions enter at the next open and exit at the reaction close. The bad news test buys after falls of at least 3% and holds for 20 trading days.

| Setting | Finding |
| --- | --- |
| 598 announcements | Buying every event earns 18.1 basis points per announcement after costs |
| 409 bad news events | Buying every drop beats the universe average by 0.94% over 20 days |
| Ticker and dates alone, GPT model | 59.2% correct before the training cutoff and 53.3% afterward |
| Execution | Ten basis points per round trip plus borrow on shorts |

## Where the claims go beyond the evidence

**The split diagnoses a risk.** Event mix and market conditions can change across the cutoff. A six-point change cannot identify memorization by itself. Overlapping holding periods also weaken independent-event inference.

**Participation differs from selection.** An agent that buys nearly every event can earn the unconditional return. That gives little evidence of useful classification.

## Use in this repo

**Retain the warning.** `open_familyoffice/evaluation/verdict.py` can flag exposure to model training history. It cannot infer a clean cutoff from the answer. Require a dated model release, saved prompts and a later evaluation window.

**Test the judgment.** Match masked and named calls on the same events. Include a ticker-only arm, equal participation and the same execution costs. Cluster effects by issuer and date before attributing a difference to the news.
