# Capital Investments and Stock Returns

**Citation.** Sheridan Titman (University of Texas at Austin), K. C. John Wei (Hong Kong University of Science and Technology), and Feixue Xie (University of Texas at El Paso). "Capital Investments and Stock Returns". *Journal of Financial and Quantitative Analysis* 39(4), December 2004, pp. 677–700. [doi.org/10.1017/S0022109000003173](https://doi.org/10.1017/S0022109000003173).

**Status.** **Used.** `asset-growth-sp100` (a `candidate` strategy) already tests capital-expansion restraint on the S&P 100. We pair it with share-count shrink in `sp100-buyback-capex-discipline` to capture memory-cycle capital discipline around `SNDK`.

**Read.** Read on 2026-12-22 from the published abstract and RePEc/ResearchGate bibliographic summaries. The publisher gates the journal PDF behind a paywall, so exact decile spread tables were not inspected verbatim.

## Summary

**Claim.** Firms that substantially increase capital expenditures subsequently earn negative benchmark-adjusted stock returns, consistent with investor underreaction to managerial empire building.

**Method.**

- **Sample.** U.S. equities with Compustat capital expenditure and sales records.
- **Signal.** Abnormal capital investment (`CI`), defined as current-year capital expenditure scaled by sales relative to its trailing three-year average.
- **Portfolio rule.** Sort stocks into quintiles on `CI` and evaluate subsequent risk-adjusted returns against size, book-to-market, and momentum benchmarks.

**Findings, as the source reports them.**

| Setting | Reported direction | Notes |
| --- | --- | --- |
| High vs. low abnormal capex firms | Negative future benchmark-adjusted returns | Strongest among firms with high cash flow and low debt. Exact table unverified from gated PDF |
| Hostile-takeover periods | Weaker negative spread | External governance curbs empire building |

## Where the claims go beyond the evidence

- **Investment-factor overlap:** Later asset-pricing models (Fama-French five-factor CMA) absorb much of the standalone capex spread as a systematic investment factor.
- **Cyclical vs. secular capex:** In capital-intensive industries like semiconductors, capacity expansion funds node transitions. Raw capex growth therefore mixes productive R&D with peak-cycle overbuilding.
- **Accounting proxy:** Using total asset growth from `sec-xbrl` instead of Compustat capex-to-sales also captures cash accumulation and acquisitions.

## Use in this repo

- **Existing asset-growth rule:** `asset-growth-sp100` holds `candidate` status on the S&P 100 (net Sharpe 0.69), confirming that restraining balance-sheet expansion works in large-cap U.S. equities.
- **Memory-cycle relevance:** Semiconductor memory booms historically end when high cash flows and zero debt tempt producers into greenfield fab expansion. Combining `filed(assets)` restraint with `filed(shares_diluted)` shrink tests whether disciplined capital allocators outperform across cycles.
