# Apparent Predictability and Hidden Dynamics of Imperfectly Observed Valuation Gaps

## Citation

Alejandro Rodríguez Domínguez (Miralta Finance Bank) and Miquel Noguer i Alonso (Artificial Intelligence Finance Institute). The manuscript says 30 December, one day after the arXiv stamp. Preprint, [arXiv 2612.46849v1](https://arxiv.org/pdf/2612.46849v1), 29 Dec 2026. [Apparent Predictability and Hidden Dynamics of Imperfectly Observed Valuation Gaps](https://arxiv.org/abs/2612.46849v1).

## Status

**planned**. #5056 will compare raw valuation gaps with controls for stale prices.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the observation model, ETF panel, issuance results and alternative mean specifications. It did not rerun the study or inspect every figure.

## Summary

A state-space model separates a persistent premium from transient measurement noise. Even pure noise produces predictable changes when the starting level enters both predictor and response. The authors compare multiple lags, simulations and later ETF creations. Foreign closing times can make the premium reflect stale prices.

| Setting | Finding |
| --- | --- |
| 2 January 2025 to 4 December 2026 | 153 State Street ETFs and 483 trading days |
| Full sample | Median apparent speed 0.87 per day. Only 71 funds pass the stationarity screen |
| After false discovery control | 122 reject no transient part. Positive persistence below one leaves 115 |
| 115 funds, constant mean | Median persistent half-life 9.9 days. Transient share of squared daily changes 97.9% |
| Five-day share response | 0.324% versus 0.072% for one standard deviation of persistent versus transient premium. Difference t statistic 5.63 |

## Where the claims go beyond the evidence

**Selection matters.** The 115 funds do not constitute a stationarity pass list. A moving mean gives a similar fit, and level shifts can explain unresolved gaps. The paper reports no trades or costs.

**Creation is different for closed-end funds.** Their shares lack the same routine exchange mechanism. The timing argument can transfer even when the issuance response cannot.

## Use in this repo

**Audit the timestamps.** `registry/baskets/closed-end-funds.yaml` lists 220 US funds. CAF, IFN and IIF hold Asian exposures. They merit checks against local closes and fair-value adjustments. The basket lacks the daily holdings and valuation times required to classify every fund.

**Freeze one filter.** Compare a trailing five-day mean with the raw gap before the 252-day normalization in `registry/strategies/closed-end-fund-discounts-within-type.yaml`. Keep the weekly rebalance fixed. Count a new trial and measure turnover after costs. Prior test years cannot serve as fresh evidence.
