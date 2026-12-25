# Clinical trial outcomes and sponsor stock reactions

## Citation

Manish Singh, Roland Rocafort, Cathy Cai, Kien Wei Siah, and Andrew W. Lo (MIT Laboratory for Financial Engineering). *The reaction of sponsor stock prices to clinical trial outcomes: An event study analysis*. *PLoS ONE*, 17(9): e0272851, published September 2, 2022. [DOI 10.1371/journal.pone.0272851](https://doi.org/10.1371/journal.pone.0272851). Underlying data come from restricted subscriptions to Pharma Intelligence Informa (Citeline) and CRSP. Andrew W. Lo discloses personal investments and advisory roles across biotech firms and healthcare funds.

## Status

**used.** The Eli Lilly report ([LLY](../tickers/LLY.md)) and the `LLY` strategy family use this study to separate big-pharma gap risk from small-cap biotech risk. It motivates volatility-managed and cross-asset switching rules over single-event trading.

## Read

Read on 2026-12-25 directly from the open-access HTML article on PLOS ONE. The abstract, introduction, literature review, results text, and conclusion came back verbatim. Embedded figures (Figures 1 to 6) and image-based tables (Tables 1 to 8 and S1 File) did not render as text. Exact regression table cells are therefore omitted.

## Summary

- **Claim:** Clinical trial outcomes generate large, asymmetric abnormal returns for sponsor stocks on specific milestone dates. Sponsor type (early biotech versus big pharma) explains more variation than phase, disease, or accrual. Even so, documented trial attributes leave most return dispersion unexplained.
- **Method:** Multi-event study across 13,807 clinical trials (2000 to 2020) linking Informa Pharmaprojects records to CRSP daily stock returns. The authors test four candidate dates per trial (primary completion, endpoint report, earliest publication, and enrollment close) over a two-week window around day 0. They then regress day 0 to day 1 abnormal returns on outcome type, phase, accrual, disease area, trial design, and sponsor type.
- **Findings, as the source reports them:**

| Setting | Reported figure |
| --- | --- |
| Sample size and span (2000 to 2020) | 13,807 clinical trial outcomes |
| Outcomes peaking on primary completion date (early positive, safety, lack of efficacy) | 9% of dataset |
| Outcomes peaking on earliest result publication date (primary endpoints met or not met) | 91% of dataset |
| Worst single-event abnormal return (safety / lack of efficacy / endpoints not met) | −80% / −90% / −100% |
| Best single-event abnormal return (early positive / primary endpoints met) | +137% / +485% |
| Unsuccessful trials post-event drift (two-week window after day 0) | Cumulative abnormal returns continue to fall |

## Where the claims go beyond the evidence

- **Restricted data prevents replication.** Both Pharmaprojects and CRSP require commercial licenses, so independent researchers cannot check the event-date alignment or sponsor classifications without paid feeds.
- **Large unexplained variance.** The authors themselves note a statistically significant regression constant, proving that observable trial metadata cannot explain most excess return dispersion. They hypothesize unmeasured media hype or drug importance, which they do not test.
- **No trading-cost or portfolio test.** The event study measures average abnormal returns on day 0 and day 1 without bid-ask spreads, shorting constraints, or calendar-time portfolio Sharpe ratios.
- **Look-ahead risk in milestone dates.** Assigning primary completion to 9% of trials and publish date to 91% requires knowing the outcome type in advance. A live rule cannot select the event date before the release.

## Use in this repo

- **Explains big-pharma versus biotech tail structure.** Matches the gap between `LLY` (27.61% annual volatility) and small-cap biotech benchmarks in [IBB](../tickers/IBB.md) and [clinical-trial-success-rates](clinical-trial-success-rates.md).
- **Motivated `LLY` drawdown and volatility controls.** Even for a mega-cap sponsor, late-stage failures create −10% to −14% gaps, as with Lilly's solanezumab Phase III failure in November 2016. Volatility-scaled exposure and defensive peer switching manage this gap risk better than event-chasing rules.
- **Aligns with our data limits.** As documented in [BioPharmCatalyst](biopharmcatalyst.md), free sources lack point-in-time trial calendars. Therefore, the repo does not build pre-announcement trial-betting rules and instead tests price, volatility, and peer-rotation signals on `LLY`.
