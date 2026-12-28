# Does Geopolitical Risks Predict Stock Returns and Volatility of Leading Defense Companies?

**Citation.** Nicholas Apergis (University of Piraeus), Matteo Bonato (University of Johannesburg), Rangan Gupta (University of Pretoria), and Clement Kyei (University of Pretoria). "Does Geopolitical Risks Predict Stock Returns and Volatility of Leading Defense Companies? Evidence from a Nonparametric Approach." *Defence and Peace Economics*, Vol. 29, No. 6, pp. 684–696, 2018. DOI: [10.1080/10242694.2017.1292097](https://doi.org/10.1080/10242694.2017.1292097).

**Status.** **used** — motivates volatility-managed and regime-filtered `ppa-*` strategies rather than naive headline-return chasing in `docs/tickers/PPA.md`.

**Read.** Read bibliographic details, nonparametric causality design, and headline predictability results via web search summaries on 2026-12-28. We did not inspect the full PDF verbatim.

## Summary

- **Claim:** Geopolitical risk does not predict future stock returns of leading defense companies, but it predicts realized volatility for half of them.
- **Method:** The authors test monthly data from January 1985 to June 2016 across 24 leading global defense companies. They apply a $k$-th-order nonparametric causality-in-quantiles test from the geopolitical risk (GPR) index to each stock's returns and squared returns (realized volatility). This nonparametric method avoids linear misspecification in standard Granger tests.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Sample period | Monthly global defense equities | Jan 1985 – Jun 2016 |
| Cross-section | Leading global defense companies | 24 firms |
| Return predictability from GPR | Nonparametric causality-in-quantiles | None (0% significant) |
| Volatility predictability from GPR | Nonparametric causality-in-quantiles | 50% of defense firms |

## Where the claims go beyond the evidence

- **In-sample quantile causality only.** Nonparametric causality tests establish in-sample dependence, not out-of-sample forecast accuracy or net-of-cost trading gains.
- **Monthly frequency.** Monthly GPR bars miss multi-day repricing spikes around sudden military flashpoints or defense budget votes.
- **Survivorship in the 24-firm panel.** Selecting leading defense firms retrospectively excludes acquired, merged, or failed contractors from the 1985–2016 window.

## Use in this repo

- **Explains why volatility targeting beats headline chasing.** If geopolitical shocks predict defense-equity volatility rather than directional returns, volatility-managed exposure (`ppa-vol-managed-long-trend`, `ppa-vix-calm-regime-trend`) should outperform raw event-chasing.
- **Tempers naive "flight-to-arms" narratives.** Investors often assume conflict headlines guarantee positive defense returns, yet Apergis et al. find zero return predictability across 24 contractors.
- **Grounds `docs/tickers/PPA.md` Section 5.** Complements [Measuring Geopolitical Risk](measuring-geopolitical-risk.md) with a direct test on defense-sector equities.
