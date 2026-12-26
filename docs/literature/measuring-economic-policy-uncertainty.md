# Measuring Economic Policy Uncertainty

**Citation.** Scott R. Baker (Northwestern University), Nicholas Bloom (Stanford University), and Steven J. Davis (University of Chicago). "Measuring Economic Policy Uncertainty." *Quarterly Journal of Economics*, Vol. 131, No. 4, pp. 1593–1636, November 2016. DOI: [10.1093/qje/qjw024](https://doi.org/10.1093/qje/qjw024). Data portal: [policyuncertainty.com](https://www.policyuncertainty.com/).

**Status.** **used** — provides the daily U.S. Economic Policy Uncertainty index (`USEPUINDXD` on FRED), used in `option-side-policy-uncertainty`, `lmt-epu-policy-uncertainty-shield`, and `docs/tickers/LMT.md` (closes #4275).

**Read.** Read bibliographic details, index construction rules, human-audit scope, and headline empirical findings via web search summaries on 2026-12-26. We did not inspect the full PDF or online appendix verbatim.

## Summary

- **Claim:** Policy-related economic uncertainty fluctuates sharply over time and reduces investment, employment, and output, especially in government-dependent sectors such as defense.
- **Method:** The authors build monthly and daily newspaper indices. They count articles containing at least one term from economy, policy, and uncertainty. The monthly U.S. benchmark combines ten major newspapers with expiring tax provisions and forecaster disagreement. The daily U.S. series (`USEPUINDXD`) scans Access World News newspapers and scales counts to a 1985–2009 mean of 100.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Human audit sample | Articles read to validate automated counts | 12,000 articles |
| Monthly U.S. newspaper panel | Leading U.S. daily papers, 1985–present | 10 newspapers |
| Peak real GDP response | VAR shock calibrated to 2006–2011 rise | −3.2% |
| Peak private investment response | Same VAR policy-uncertainty shock | −16.0% |
| Peak employment response | Same VAR policy-uncertainty shock | −2.3 million jobs |
| Policy-sensitive firm impact | Defense, health care, finance, construction | Higher volatility, lower investment |

## Where the claims go beyond the evidence

- **Daily vintage revisions.** Newspapers enter Access World News archives with uneven lags, so later vintages revise earlier daily `USEPUINDXD` counts.
- **Pre-2014 back-fill.** ALFRED records the first real-time vintage of `USEPUINDXD` on 2014-03-27. Earlier values in FRED reflect revised historical series rather than point-in-time releases.
- **Overlap with market volatility.** Newspaper uncertainty spikes during equity drawdowns and correlates with `VIXCLS`. Text counts often react after prices already move.
- **Aggregate policy mix.** The headline index pools fiscal, monetary, regulatory, and national-security stories, so defense budget fights mix with unrelated tax or banking disputes.

## Use in this repo

- **Documents `USEPUINDXD` limits for #4275.** `registry/tickers/USEPUINDXD.yaml` ingests FRED's daily series, and `option-side-policy-uncertainty` already tests it on options overlays. Backtests before 2014-03-27 rely on estimated release lags over revised history.
- **Motivates defense policy-uncertainty testing.** Baker, Bloom, and Davis single out defense contractors as policy-sensitive firms. `lmt-epu-policy-uncertainty-shield` tests whether rotating between `LMT` and `SPY` on `USEPUINDXD` beats equal shares.
- **Complements geopolitical risk and political uncertainty.** This review pairs with [Measuring Geopolitical Risk](measuring-geopolitical-risk.md) and [Political Uncertainty and Risk Premia](political-uncertainty-risk-premia.md).
