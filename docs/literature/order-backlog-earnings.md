# Does the Stock Market Fully Appreciate Order Backlog

**Citation.** Shivaram Rajgopal (University of Washington), Terry Shevlin (University of Washington), and Mohan Venkatachalam (Stanford University). "Does the Stock Market Fully Appreciate the Implications of Leading Indicators for Future Earnings? Evidence from Order Backlog." *Review of Accounting Studies*, Vol. 8, No. 4, pp. 461–492, December 2003. DOI: [10.1023/A:1027364031775](https://doi.org/10.1023/A:1027364031775).

**Status.** **used** — motivates backlog-driven trend and industrial rotation strategies (`pwr-industrial-grid-rotation`, `pwr-hyperscaler-grid-lead`) and the economic-driver analysis in `docs/tickers/PWR.md`.

**Read.** Read bibliographic metadata, abstract, and empirical findings via web search summaries on 2026-12-24. We did not inspect the full PDF or regression tables verbatim.

## Summary

- **Claim:** Order backlog is a leading indicator of future earnings, yet equity investors misprice its implications for future profitability and generate predictable abnormal returns.
- **Method:** The authors analyze Compustat firms reporting order backlog alongside CRSP stock returns from 1981 to 1999. They test earnings-forecasting regressions and hedge portfolios sorted on cross-sectional order-backlog changes.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Sample period | Compustat/CRSP firms reporting backlog | 1981–1999 |
| Predictive power | Regression of future earnings on order backlog | Statistically significant positive link |
| Market pricing | Mishkin test and hedge-portfolio sorts | Significant mispricing of backlog persistence |

## Where the claims go beyond the evidence

- **Historical U.S. manufacturing sample.** The 1981–1999 panel predates modern utility-scale grid engineering contracts and real-time remaining performance obligations (RPO) disclosures.
- **Reporting heterogeneity.** Backlog definitions differ across contractors because unsigned framework agreements and multi-year master service agreements vary in cancellation risk.
- **Gross of trading costs.** Cross-sectional hedge portfolios rely on smaller industrial issuers where implementation costs reduce realized alpha.

## Use in this repo

- **Frames Quanta Services' backlog engine.** Quanta Services (`PWR`) exited Q3 2026 with a record $63.7 billion backlog and $41.8 billion in RPO, making backlog persistence a core fundamental driver in `docs/tickers/PWR.md`.
- **Motivates price-trend proxies.** Because our store does not yet ingest structured quarterly RPO tables, strategies `pwr-industrial-grid-rotation` and `pwr-hyperscaler-grid-lead` test whether medium-term price momentum tracks backlog expansion.
- **Complements earnings-drift literature.** This review pairs with [Post-Earnings-Announcement Drift](post-earnings-drift.md).
