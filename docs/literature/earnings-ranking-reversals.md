# Do language models read earnings news correctly?

**Citation.** Haonan Xia (Carnegie Mellon University). *Do Language Models Read Earnings News Correctly? Ranking Reversals in Financial Sentiment Scores*. [arXiv:2612.48760v1](https://arxiv.org/abs/2612.48760v1), 30 December 2026. Preprint, no venue given. Appendix E describes a replication package. The [source archive](https://arxiv.org/src/2612.48760) includes the paper and figures. I found no code or data link, funding statement or tool disclosure.

**Status.** Planned. [#1973](https://github.com/8W9aG/open-familyoffice/issues/1973) compares models with different training cutoffs. Paired rewrites can show which models also differ in how they read the same facts.

**Read.** On 31 December 2026 UTC, a model assistant extracted the [PDF](https://arxiv.org/pdf/2612.48760). We had the original abstract, sections 1–9 and appendices A–E as text. We checked the methods, tables and limits directly. No section came only as a summary. We did not inspect the plots or run the models.

## Summary

**Claim.** A model can tell which quantity exceeds the other and still rank an earnings miss above a beat. Its preference for an upward word can outweigh its response to the order of the quantities.

**Method.** Xia writes four sentences per case. Two describe a beat and two describe a miss. Each fact has one version with earnings as the subject and one with the forecast as the subject.

| Subject | Beat | Miss |
| --- | --- | --- |
| Earnings | Earnings exceeded estimates. | Earnings fell short of estimates. |
| Forecast | Estimates fell short of earnings. | Estimates exceeded earnings. |

These examples illustrate the design. Across each row, the beat should score higher. A joint pass requires both rows to pass. Opposite signs count as a reversal. A zero gap counts as a tie. Comparing sentences with the same verb across rows tests whether the score responds to who exceeded whom. A model that only counts words would tie on those swaps.

Xia tests 900 groups of four synthetic sentences, including costs, where lower spending counts as favorable when other conditions stay equal. FinBERT uses its positive class logit minus its negative class logit. ChronoBERT, ChronoGPT, PIT-1B, PIT-4B and base Gemma 2 9B each use two prompts, News and Shares. Each score subtracts the mean unfavorable token logit from the mean favorable token logit. The Chrono and PIT models use December 2022 snapshots.

**Findings.** Table 3 covers 20 names in eight short earnings templates. The first four counts each use 160 cases. The last column uses 320 comparisons.

| Model and prompt | Earnings first correct | Forecast first correct | Both correct | Reversals | Same word correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| FinBERT classifier | 160 | 0 | 0 | 160 | 228 |
| ChronoBERT News | 152 | 16 | 8 | 152 | 184 |
| ChronoBERT Shares | 82 | 81 | 3 | 157 | 201 |
| ChronoGPT News | 160 | 0 | 0 | 160 | 218 |
| PIT-1B News | 160 | 0 | 0 | 160 | 260 |
| PIT-4B News | 160 | 0 | 0 | 160 | 245 |
| Gemma News | 160 | 0 | 0 | 160 | 314 |

ChronoBERT News favors the miss with the forecast first in 144 cases. Eight more reverse in the other direction. ChronoBERT Shares has positive mean gaps in both rows despite 157 reversals.

| Further test | Joint passes |
| --- | ---: |
| Gemma News, explicit earnings per share figures (Table 5) | 100/100 |
| Gemma News, short sentences after adjustment (Table 6) | 157/160 |
| ChronoBERT News, same adjustment method | 3/160 |
| ChronoGPT News, same adjustment method | 28/160 |

For each test case, Xia estimates the average preference for upward words from the other 19 names and seven templates. He subtracts that offset for upward words and adds it for downward words. The adjustment helps Gemma far more than either Chrono model.

## Where the claims go beyond the evidence

**The sample cannot tell us how often traders see a reversal.** Xia stresses that changing 20 names repeats the same construction. The 39,600 deterministic scores describe only these examples. Xia gives no random seeds, confidence intervals or multiple testing corrections. The study does not measure how often real reports put the forecast first.

**The adjustment needs a fresh test.** Xia chose the adjustment after seeing outputs. Holding out names and templates protects the estimate from direct reuse. It leaves the choice of method open to selection bias. The scores also cannot identify the internal mechanism behind a word preference.

**The test stops at scores.** Xia tests token and classifier scores. He et al. trade on embeddings. Neither the frequency of changed holdings nor the effect on a published Sharpe ratio follows from these counts.

## Use in this repo

**Check reading alongside timing.** The [lookahead review](lookahead-bias-mitigation.md) recommends a vintage whose training ends before the test window. For #1973, freeze each model, prompt and scoring rule. Check actual earnings and the earlier consensus against dated sources. Hold out publishers and dates. For each template report both correct, both wrong, each reversal direction and ties. Two wrong rankings agree, so agreement alone misses a failure.

**Trace a reversal to a trade.** Keep times, fitted coefficients, costs and portfolio rules unchanged. Compare ranks, holdings, turnover and net returns across rewrites. Report these beside the model gap. Reading errors can change that gap even when both models lack future data.

**Keep the check advisory.** [#1970](https://github.com/8W9aG/open-familyoffice/issues/1970) scrambles future inputs and checks that today's request stays identical. A rewrite changes today's request on purpose. For earnings sentiment, require the beat to outrank the miss in both forms when scoring the diagnostic. Exact score equality adds no evidence about that order. A universal verdict gate would need evidence across tasks and a protocol decision.

**Respect the task.** The [narrative DCF trial](../../registry/strategies/narrative-dcf-sp100.md) extracts valuation inputs from filings for 20 stocks. Its Sharpe ratio was 0.55 against 0.97 for buy and hold. A useful rewrite there would track changes in valuation inputs and crossings of the 15% upside threshold. Xia's test cannot explain that rejection.
