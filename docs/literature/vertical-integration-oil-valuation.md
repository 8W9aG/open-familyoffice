# Vertical Integration and Value-Relevance in Oil and Gas Producers

**Citation.** Bård Misund (University of Stavanger). "Vertical integration and value-relevance: Empirical evidence from oil and gas producers". *Cogent Economics & Finance* 4(1), 2016, 1264107. [doi.org/10.1080/23322039.2016.1264107](https://doi.org/10.1080/23322039.2016.1264107).

**Status.** **Used.** Motivates comparing integrated supermajor `XOM` against pure-play upstream producers and refining crack margins in `docs/tickers/XOM.md`, `xom-refining-crack-margin-regime`, `xom-upstream-divergence-spread`, and `xom-cvx-supermajor-momentum`.

**Read.** Read on 2026-12-24 from the open-access publisher abstract and methodology overview. Regression coefficient tables across every subsample were not transcribed verbatim.

## Summary

**Claim.** Vertical integration alters how investors value oil and gas financial statements, because downstream refining and marketing smooth upstream earnings volatility. However, pure-play exploration and production firms do not show lower earnings value-relevance than integrated majors once models include reserve disclosures.

**Method.**

- **Global panel.** Uses IHS Herold accounting and proved-reserve data for international oil and gas companies from 1992 to 2013.
- **Continuous integration measure.** Measures vertical integration continuously as the ratio of upstream oil and gas net accumulated costs to total assets, rather than a binary label.
- **Valuation regression.** Regresses market capitalization on book equity, net income, proved reserves, and interaction terms with vertical integration, trimming extreme 0.5% tails.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Sample period | 1992 to 2013 | Global IHS Herold oil and gas company panel |
| Integration proxy | Upstream assets / total assets | Continuous ratio replaces binary classification |
| Earnings value-relevance | Not lower for E&P firms | Reserve disclosures offset upstream asset risk |
| Earnings volatility | Lower for integrated majors | Downstream refining cushions upstream swings |

## Where the claims go beyond the evidence

- **Annual accounting frequency:** Annual valuation regressions cannot test whether downstream integration protects integrated majors during fast intra-year crude oil drawdowns.
- **Reserve reporting differences:** Accounting rules across jurisdictions (IFRS versus U.S. GAAP) and successful-efforts versus full-cost methods can blur cross-company comparisons.
- **Post-2013 energy transition:** The 1992–2013 sample predates U.S. tight-oil capital discipline and post-2020 refining capacity closures.

## Use in this repo

- **Downstream cushion tests:** ExxonMobil's Energy Products segment earned $9.82 billion pretax in Q3 2026, nearly matching Upstream ($10.15 billion). Misund's vertical-integration framework motivates `xom-refining-crack-margin-regime` (`HO=F` vs `CL=F`) and `xom-upstream-divergence-spread` (`XOM` vs `OXY`).
- **Supermajor peer comparison:** Motivates pairing `XOM` directly with fellow integrated supermajor `CVX` in `xom-cvx-supermajor-momentum` and `xom-cvx-pairs-reversion`.
