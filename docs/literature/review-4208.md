# PredictionMarketBench — A SWE-bench-Style Framework for Backtesting Trading Agents on Prediction Markets

## Citation

Avi Arora (Oddpool contact) and Ritesh Malpani. No separate institutional affiliation in the byline. Preprint, [arXiv 2602.00133v1](https://arxiv.org/pdf/2602.00133v1), 28 Jan 2026. [PredictionMarketBench — A SWE-bench-Style Framework for Backtesting Trading Agents on Prediction Markets](https://arxiv.org/abs/2602.00133v1).

## Status

**planned**. #3649 will measure fill sensitivity for maker orders.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the simulator, policies, tables 1–6, limitations and agent instructions. It did not rerun the study or inspect every figure.

## Summary

Four Kalshi episodes cover cryptocurrency, weather and sports. Each starts with $1,000 and runs at five-minute intervals. A seeded agent places a random one-to-three-contract order on 10% of steps with a ten-contract cap. The band rule buys lower crossings and hedges upper crossings using 20 midpoint observations and two standard deviations. GPT-4.1 nano can request quotes and trade subject to fee guidance.

| Setting | Finding |
| --- | --- |
| Table 6, aggregate across episodes | Net result and reported return |
| Bands, 714 contracts | +$66.68 and +1.67% |
| Language model, 2,077 contracts | −$110.62 and −2.77% |
| Random, 83 contracts | −$5.13 and −0.13% |

## Where the claims go beyond the evidence

**Turnover differs sharply.** The random policy risks much less capital. Compare matched order counts before attributing performance to the model. The authors flag the small sample. The episodes cannot establish a repeatable premium or a confidence interval across markets.

**Replay omits feedback.** Historical orders cannot respond to the simulated agent. Queue assumptions matter for the band rule’s resting orders.

## Use in this repo

**Reconcile fill policies.** `open_familyoffice/betting/event_replay.py` uses subsequent trades at hourly or daily steps. A maker needs a trade through its limit. PredictionMarketBench uses book events and a trade-based queue. Reconstruct both policies on identical episodes before comparing returns.

**Preserve the observations.** Log the prompt, tool calls, book and fee schedule at each decision. Trade prints alone cannot supply five-minute midpoints or reproduce an agent’s discretionary interpretation.
