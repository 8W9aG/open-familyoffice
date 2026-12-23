# The Inventory Growth Spread

**Citation.** Frederico Belo (University of Minnesota) and Xiaoji Lin (London School of Economics). "The Inventory Growth Spread". *Review of Financial Studies* 25(1), January 2012, pp. 278–313. [doi.org/10.1093/rfs/hhr067](https://doi.org/10.1093/rfs/hhr067).

**Status.** **Used.** Motivates `stx-storage-inventory-discipline` and the manufacturing working-capital analysis in `docs/tickers/STX.md`.

**Read.** Read on 2026-12-23 from the published Oxford Academic abstract, RePEc record, and secondary empirical summaries. The publisher gates the final journal PDF, so sub-period tables were not inspected verbatim.

## Summary

**Claim.** Firms with low inventory growth earn significantly higher future stock returns than firms with high inventory growth.

**Method.**

- **Sample.** U.S. non-financial, non-regulated common stocks from July 1965 to December 2009 using CRSP and Compustat, requiring two years of prior data.
- **Signals.** Annual inventory growth rate sorted into decile portfolios each year.
- **Evaluation.** Value-weighted and equal-weighted low-minus-high portfolio returns, CAPM and Fama-French three-factor alphas, and a production-based asset pricing model with inventory adjustment costs.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Low minus high inventory growth (value-weighted) | About 6.6% per year | July 1965 to December 2009 |
| Low minus high inventory growth (equal-weighted) | About 10.7% per year | Stronger in smaller firms |
| Factor alphas | Positive and statistically significant | Not explained by CAPM or Fama-French three-factor model |

## Where the claims go beyond the evidence

- **Cross-sectional vs. single-name timing:** The paper tests a broad cross-sectional decile spread across all non-financial stocks, not a single-name timing rule on one hardware manufacturer.
- **Build-to-order cycles:** In cloud storage, intentional inventory build ahead of qualified hyperscaler product ramps can signal rising demand rather than unsold stock.
- **Accounting granularity:** Standard SEC XBRL feeds do not always separate raw materials from finished goods, which blurs supply-chain buffer builds against demand slowdowns.

## Use in this repo

- **Complements accruals literature:** Extends `docs/literature/inventory-changes-future-returns.md` (Thomas & Zhang, 2002) with a production-based asset pricing framework.
- **Testable proxy:** We test working-capital and asset-growth discipline relative to revenue growth on `STX` in `stx-storage-inventory-discipline`.
