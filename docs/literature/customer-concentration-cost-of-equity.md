# Customer Concentration Risk and the Cost of Equity Capital

**Citation.** Dan S. Dhaliwal (University of Arizona), J. Scott Judd (University of Illinois at Chicago), Matthew Serfling (University of Tennessee), and Sarah Shaikh (University of Washington). "Customer concentration risk and the cost of equity capital". *Journal of Accounting and Economics* 61(1), February 2016, pp. 23–48. [doi.org/10.1016/j.jacceco.2015.03.005](https://doi.org/10.1016/j.jacceco.2015.03.005).

**Status.** **Used.** Frames the equity risk premium and financing cost of extreme corporate buyer dependence in `docs/tickers/TSSI.md` and motivates customer-linked risk-control strategies on `TSSI`.

**Read.** Read on 2026-12-29 from the published abstract and bibliographic summaries. The publisher gates the full PDF, so regression tables and exact basis-point point estimates were not inspected verbatim.

## Summary

**Claim.** A supplier with a concentrated corporate customer base faces a higher ex-ante cost of equity capital and a higher cost of debt. Government customers reverse this sign because sovereign buyers carry negligible default risk.

**Method.**

- **Sample.** U.S. public suppliers disclosing major customers (>=10% of sales) under SFAS 131 in Compustat segment files.
- **Cost of equity proxies.** Estimates implied cost of equity from analyst earnings forecasts across four standard models (Claus and Thomas, Gebhardt et al., Ohlson and Juettner-Nauroth, and Easton).
- **Identification.** Uses propensity-score matching and instrumental-variable regressions to separate customer concentration risk from firm size and leverage.

**Findings, as the source reports them.**

| Finding | Direction | Mechanism |
| --- | --- | --- |
| Corporate customer concentration | Higher cost of equity | Cash-flow volatility and customer-loss risk |
| Switching and loss severity | Stronger penalty | Larger profit drop if a major buyer leaves |
| Government customer concentration | Lower cost of equity | Negligible sovereign default and distress risk |
| Corporate debt markets | Higher cost of debt | Lenders price the same buyer-loss tail risk |

## Where the claims go beyond the evidence

- **Implied cost of equity noise:** Analyst-forecast cost-of-equity proxies depend on biased consensus growth forecasts, especially for small-cap suppliers with thin coverage.
- **Annual 10-K granularity:** Major-customer shares update once per year in Form 10-K footnotes, missing intra-year contract renewals or backlog shifts.
- **No direct trading rule:** Higher ex-ante required returns do not guarantee positive realized returns when a single buyer shock hits.

## Use in this repo

- **Single-buyer risk lens:** Explains why `TSSI` trades with extreme volatility and deep drawdowns while ~99% of its revenue comes from one U.S. IT OEM customer (`DELL`), as documented in `docs/tickers/TSSI.md`.
- **Contrast with efficiency gains:** Pairs with [Patatoukas (2012)](customer-base-concentration.md), which documents operating-efficiency upside from buyer concentration. Together they define the risk-versus-efficiency tension for `TSSI`.
- **Testable strategies:** Motivates testing whether customer-trend filters (`DELL`), volatility scaling, and defensive barbells tame `TSSI`'s buyer-concentration tail risk.
