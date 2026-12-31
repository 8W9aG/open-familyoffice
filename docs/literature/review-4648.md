# LLM Trading Agents Earn Beta, Not Alpha — A Look-Ahead-Free Benchmark

## Citation

Jackson Wang. The byline gives no affiliation. [Public MIT repository](https://github.com/jackson-cmd/risk-aware-trading-agents) for rta-bench-1. Separate data redistribution rights remain unverified. Preprint, [arXiv 2611.19530v1](https://arxiv.org/pdf/2611.19530v1), 14 Nov 2026. [LLM Trading Agents Earn Beta, Not Alpha — A Look-Ahead-Free Benchmark](https://arxiv.org/abs/2611.19530v1).

## Status

**planned**. #5055 will compare agent performance with matched random holdings and masked inputs.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the clock, universe, factor regressions, random controls and news ablations. It did not rerun the study or inspect every figure.

## Summary

Agents see 56 stocks through the close, with headlines available from their publication minute. Orders fill at the next open. A long-only portfolio holds at most ten names. Wang compares masked and named runs in 2020, 2022 and 2026. The regression uses excess market return, small stocks versus SPY, Nasdaq 100 versus SPY and momentum with four Newey–West lags.

| Setting | Finding |
| --- | --- |
| 91 runs, six models, four providers | Median factor share of 78%. No significant alpha |
| Paired seeds | Mean absolute return difference of 5.2 percentage points |
| Buy on a beat or raised outlook and short on a miss or cut | Calendar timing earns 32.0 basis points across 444 trades. Publication timing loses 6.7 across 458 |
| Headline removal | Mean return difference of −0.3 percentage points |
| Random controls per run | 1,000 decision substitutions and 200 matched portfolios |

## Where the claims go beyond the evidence

**The four factors use tradable proxies.** This differs from a standard Fama–French regression. Attribution depends on the chosen universe and short windows. Every model could have seen 2020 and 2022 during training. The clock prevents future inputs but cannot remove prior knowledge.

**Ablation has limited scope.** The paired test covers two models. Similar average returns leave room for event-specific effects.

## Use in this repo

**Match opportunity and risk.** In #5055 preserve date, direction and sector when replacing each decision. Also preserve daily weights in a separate portfolio comparison. Record the seed and use a dated sector map. A final list of constituents can leak survival.

**Check publication time.** Compare identical prompts with true, shuffled and absent news. Retain the warning in `open_familyoffice/evaluation/verdict.py` even when the replay clock passes. Measure cumulative gains after costs against the matched portfolios.
