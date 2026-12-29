# Inter-Firm Linkages and the Wealth Effects of Financial Distress Along the Supply Chain

**Citation.** Michael G. Hertzel (Arizona State University), Zhi Li (Chapman University), Micah S. Officer (Loyola Marymount University), and Kimberly J. Rodgers (University of Alabama). "Inter-firm linkages and the wealth effects of financial distress along the supply chain". *Journal of Financial Economics* 87(2), February 2008, pp. 374–387. [doi.org/10.1016/j.jfineco.2007.01.005](https://doi.org/10.1016/j.jfineco.2007.01.005).

**Status.** **Used.** Frames upstream supply-chain contagion and relationship-specific investment risk for `TSSI` in `docs/tickers/TSSI.md` and motivates cross-asset distress-hedge strategies.

**Read.** Read on 2026-12-29 from the published abstract and bibliographic summaries. The publisher gates the full PDF, so exact event-window CAR tables were not inspected verbatim.

## Summary

**Claim.** Financial distress and bankruptcy filings by major corporate customers impose significant negative wealth shocks on upstream suppliers. Losses deepen when suppliers hold relationship-specific investments or face industry contagion.

**Method.**

- **Sample.** Roughly 250 to 300+ corporate bankruptcy and distress filings matched to major upstream suppliers. Customer links come from Compustat segment disclosures (>=10% of sales) and CRSP returns.
- **Event study.** Computes cumulative abnormal returns for linked suppliers around both initial distress announcements and formal Chapter 11 filings.
- **Cross-sectional tests.** Splits supplier losses by relationship-specific assets, customer bargaining power, and horizontal industry contagion.

**Findings, as the source reports them.**

| Finding | Direction | Condition |
| --- | --- | --- |
| Supplier filing CARs | Significantly negative | Upstream suppliers lose value around customer distress |
| Relationship-specific assets | Deeper supplier losses | Dedicated capacity cannot pivot quickly to new buyers |
| Intra-industry contagion | Amplifies supplier hit | Rivals of the distressed buyer also cut orders |
| Pre-filing distress | Early price impact | Markets begin repricing suppliers before formal bankruptcy |

## Where the claims go beyond the evidence

- **Extreme distress focus:** Chapter 11 filings capture tail insolvency events, not routine capex pauses or inventory digestion cycles at solvent hyperscalers.
- **Disclosure threshold:** The 10% SFAS 131 cutoff misses smaller but operationally critical buyer links.
- **Symmetric timing:** Event studies measure immediate announcement losses, not whether systematic trend or volatility rules can exit before distress peaks.

## Use in this repo

- **Dedicated-facility risk:** Connects directly to `TSSI`'s seven-year Georgetown facility leases and dedicated liquid-cooled AI rack integration lines built for one anchor OEM (`DELL`) in `docs/tickers/TSSI.md`.
- **Supply-chain suite:** Complements [Cohen and Frazzini (2008)](economic-links-predictable-returns.md) and [Dhaliwal et al. (2016)](customer-concentration-cost-of-equity.md) by showing how customer stress propagates upstream to dedicated suppliers.
- **Testable strategies:** Motivates testing whether customer-momentum gates (`DELL`, `NVDA`) and safe-haven barbells (`GLD`, `TLT`) protect `TSSI` during hardware-cycle downturns.
