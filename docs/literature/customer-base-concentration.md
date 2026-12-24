# Customer-Base Concentration: Implications for Firm Performance and Capital Markets

**Citation.** Panos N. Patatoukas (University of California, Berkeley). "Customer-Base Concentration: Implications for Firm Performance and Capital Markets". *The Accounting Review* 87(2), March 2012, pp. 363–392. [doi.org/10.2308/accr-10198](https://doi.org/10.2308/accr-10198).

**Status.** **Used.** Motivates `wdc-hyperscaler-capex-lead`, `wdc-ai-infra-rotation`, and the cloud-customer concentration analysis in `docs/tickers/WDC.md`.

**Read.** Read on 2026-12-23 from the published abstract and bibliographic summary. The publisher gates the full journal PDF, so decile portfolio tables were not inspected verbatim.

## Summary

**Claim.** Suppliers with concentrated customer bases earn higher accounting returns through lower SG&A costs and faster inventory turnover. Changes in concentration also predict future stock returns.

**Method.**

- **Sample.** U.S. public manufacturing and industrial suppliers reporting major customers (>10% of sales) under SFAS 131 from 1977 through 2006.
- **Concentration index.** Builds a Herfindahl-style customer concentration metric from disclosed major-customer revenue shares.
- **Performance and return tests.** Tests how levels and annual changes in customer concentration relate to gross margins, SG&A efficiency, ROA, and future stock returns.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Operating efficiency | Lower SG&A, higher asset turnover | Collaboration with major buyers cuts overhead |
| Gross margin trade-off | Tighter pricing offset by efficiency | Net ROA rises with customer concentration |
| Stock market reaction | Positive abnormal returns on rising concentration | Investors underreact to efficiency gains |

## Where the claims go beyond the evidence

- **Symmetric upside versus tail risk:** High customer concentration boosts efficiency during expansions but amplifies revenue cliffs when two or three buyers pause capex.
- **Annual disclosure lag:** Major-customer shares appear once per year in Form 10-K footnotes, too slowly for weekly tactical trading.
- **Hyperscaler oligopsony:** Modern cloud buyers (`MSFT`, `AMZN`, `GOOGL`, `META`) represent a far more concentrated buyer pool than 1977–2006 manufacturing customers.

## Use in this repo

- **Cloud revenue lens:** Explains how `WDC`'s shift to 88% cloud revenue lifted non-GAAP gross margins to 58.1% in Q1 FY2027. It also explains `WDC`'s acute hyperscaler digestion risk in `docs/tickers/WDC.md`.
- **Testable strategies:** Motivates testing whether hyperscaler customer momentum leads `WDC` (`wdc-hyperscaler-capex-lead`) and cross-sectional AI storage-compute rotation (`wdc-ai-infra-rotation`).
