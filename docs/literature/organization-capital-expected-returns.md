# Organization Capital and the Cross-Section of Expected Returns

**Citation.** Andrea L. Eisfeldt (University of California, Los Angeles) and Dimitris Papanikolaou (Northwestern University). "Organization Capital and the Cross-Section of Expected Returns". *The Journal of Finance* 68(4), August 2013, pp. 1365–1406. [doi.org/10.1111/jofi.12034](https://doi.org/10.1111/jofi.12034).

**Status.** **Used.** Explains why enterprise-software platforms with heavy SG&A and key-talent investment carry distinct systematic risk and return profiles, directly informing `MSFT` research.

**Read.** Read on 2026-12-27 from the RePEc abstract and published author summaries. The full journal PDF sits behind a paywall, so detailed robustness tables remain unverified.

## Summary

**Claim.** Firms with high organization capital earn higher average stock returns than firms with low organization capital. Shareholders share cash flows with key talent whose outside options vary with aggregate shocks.

**Method.**

- **Model.** A dynamic general equilibrium model where organization capital resides partly in key employees who can leave for outside options.
- **Measure.** Accumulate selling, general, and administrative (`SG&A`) expenses through a perpetual inventory method, then scale by total assets within each industry.
- **Baselines.** Test quintile spreads against CAPM, Fama-French three-factor, and Carhart four-factor models.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| High minus low organization-capital quintiles | 4.7% to 4.8% a year | Industry-adjusted ratio of cumulated SG&A to total assets |
| Long-short Sharpe ratio | 0.57 to 0.58 | Unexplained by CAPM, Fama-French three-factor, or Carhart models |

## Where the claims go beyond the evidence

- **Noisy accounting proxy:** Cumulated `SG&A` mixes enterprise software engineering and sales networks with overhead, rent, and marketing waste.
- **Industry scaling:** Raw organization-capital ratios vary sharply across sectors, so results depend on industry-relative sorting.
- **Key-talent mobility:** Large cloud platforms bind software engineers with multi-year stock grants and proprietary infrastructure, which may dampen outside-option risk relative to smaller firms.

## Use in this repo

- **Link to existing reviews:** Complements [Intangible Capital and the Investment-q Relation](intangible-capital-investment-q.md) and [Gross Profitability Premium](gross-profitability-premium.md). Standard accounting expenses software development and enterprise distribution through the income statement instead of capitalizing them.
- **Relevance to MSFT:** Microsoft built its enterprise moat on organizational capital across Windows, Office 365, and Azure sales ecosystems. That intangible base explains why traditional book-value screens miss `MSFT` while profitability and trend screens keep it.
- **Data gap:** `sec-xbrl` does not yet standardize a clean `SG&A` tag across all S&P 100 filers. Adding a normalized `sga` series would let the repo test the Eisfeldt-Papanikolaou factor directly.
