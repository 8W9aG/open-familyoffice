# Capital Investments and Stock Returns

**Citation.** Sheridan Titman (University of Texas at Austin), K. C. John Wei (Hong Kong University of Science and Technology), and Feixue Xie (University of Texas at El Paso). "Capital Investments and Stock Returns." *Journal of Financial and Quantitative Analysis*, Vol. 39, No. 4, pp. 677–700, December 2004. DOI: [10.1017/S0022109000003173](https://doi.org/10.1017/S0022109000003173).

**Status.** **used** — motivates capital-equipment cycle rotation strategies (`asml-equipment-triopoly-rotation`, `asml-rate-regime-growth-filter`) and the capex analysis in `docs/tickers/ASML.md`.

**Read.** Read bibliographic metadata, abstract, and empirical findings via web search summaries on 2026-12-24. We did not inspect the full PDF or appendix tables verbatim.

## Summary

- **Claim:** Firms that substantially increase abnormal capital expenditures earn negative benchmark-adjusted stock returns over subsequent years because investors underreact to empire-building overinvestment.
- **Method:** The authors define abnormal capital investment (CI) as current capital expenditure scaled by sales relative to its prior three-year moving average. They test benchmark-adjusted returns on U.S. equities from July 1973 to June 1996, controlling for size, book-to-market, momentum, and equity issuance.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Stock return sample | U.S. equities, monthly rebalancing | July 1973 – June 1996 |
| High-CI minus low-CI return | Characteristic-adjusted portfolios | Significantly negative |
| Cross-sectional amplification | High cash flow, low debt, weak takeover discipline | Stronger negative drift |

## Where the claims go beyond the evidence

- **U.S. industrial sample from 1973 to 1996.** The sample predates modern fabless-foundry semiconductor specialization and AI data-center capital cycles.
- **Buyer versus supplier asymmetry.** Overinvestment by chipmakers can hurt customer returns while temporarily boosting revenue and margins for monopoly equipment suppliers like ASML.
- **Annual accounting lag.** Compustat capital expenditure arrives with reporting lags and cannot time intra-year order cancellations.

## Use in this repo

- **Frames ASML as the seller of semiconductor capex.** When foundries surge capital spending, ASML captures the revenue windfall first, then absorbs the cyclical bust when excess fab capacity forces order cuts.
- **Motivates relative-strength and rate filters.** Strategies `asml-equipment-triopoly-rotation` and `asml-rate-regime-growth-filter` test whether price trend and interest-rate regimes separate productive capex booms from overinvestment busts.
- **Complements innovation literature.** This review pairs with [R&D and Stock Valuation](rd-stock-valuation.md) and [Misvaluing Innovation](misvaluing-innovation.md).
