# From Flows to Value: Cointegration Between Bitcoin Spot ETF Assets and Price

**Citation.** Taghi Guliyev and Aysu Ahmadova. "From Flows to Value: Cointegration Between Bitcoin Spot ETF Assets and Bitcoin Price". *Ledger* 10, December 2025, pp. 154–172. [doi.org/10.5195/ledger.2025.393](https://doi.org/10.5195/ledger.2025.393). Open-access journal hosted by the University of Pittsburgh Library System.

**Status.** **used**. The study tests whether US spot Bitcoin ETF net assets share a long-run cointegrating equilibrium with the Bitcoin price. Its result frames the flow-regime risk discussed in `docs/tickers/IBIT.md`.

**Read.** Read on 31 December 2026 via web search of the *Ledger* journal landing page, University of Pittsburgh archive abstract, and indexed summaries. Full Section 4 coefficient tables were not read verbatim. Numbers below come only from the published abstract and verified summaries.

**Summary.**

- **Claim.** US spot Bitcoin ETF total net assets and the spot Bitcoin price share a positive long-run cointegrating equilibrium from January 2024 through May 2025.
- **Method.** Daily observations of aggregate US spot Bitcoin ETF net assets (AUM) and spot Bitcoin price from 11 January 2024 to 16 May 2025. The authors test cointegration with Fully Modified OLS (FMOLS), Dynamic OLS (DOLS), and Canonical Cointegrating Regression (CCR). Those estimators handle endogeneity and serial correlation.
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| Sample period | Daily US spot ETF AUM and BTC price | 11 Jan 2024 – 16 May 2025 |
| Econometric estimators | Long-run equilibrium tests | FMOLS, DOLS, CCR |
| Cointegration significance | ETF net assets and BTC price | Confirmed at 10% level |
| Long-run association | Direction across estimators | Positive |

**Where the claims go beyond the evidence.**

- **Mechanical AUM-price identity.** ETF net assets equal shares outstanding multiplied by NAV per share. Because NAV tracks Bitcoin mechanically, regressing dollar AUM on price mixes price appreciation with net share creations. Studies must isolate shares or cumulative flows.
- **Weak statistical threshold.** Cointegration holds only at the 10% significance level over a 16-month window. In short trending samples, unit-root and cointegration tests have low power against spurious trend alignment.
- **Bull-regime sample.** The sample ends in May 2025 and omits the late-2026 institutional redemption wave. Long-run stability during multi-billion-dollar outflows remains untested in this paper.
- **Exact coefficients unread.** Point estimates and t-statistics from Section 4 tables were not verified from the full text.

**Use in this repo.**

- **Motivates trend and flow-regime filters.** Institutional ETF demand and price move together over multi-month horizons. Trend filters and volatility scaling can reduce exposure when redemptions turn negative, as in 2026Q4.
- **No AUM-series data in store.** Our store holds `yahoo-finance/IBIT` price and volume, not daily shares outstanding or net creation/redemption flows. Adding daily ETF shares outstanding is a clear data upgrade (`wanted:` candidate in `docs/tickers/IBIT.md`).
- **Caution against overfitting short samples.** A 16-month cointegration test at 10% significance is not a standalone trading edge. Every `ibit-*` strategy in this repo must clear out-of-sample and multiple-testing gates.
