# Behavior of the Firm Under Regulatory Constraint

**Citation.** Harvey Averch and Leland L. Johnson (RAND Corporation). "Behavior of the Firm Under Regulatory Constraint." *The American Economic Review*, Vol. 52, No. 5, pp. 1052–1069, December 1962. Stable URL: [JSTOR 1812181](https://www.jstor.org/stable/1812181).

**Status.** **used** — motivates regulated-utility customer rotation and yield-curve strategies (`pwr-utility-capex-rotation`, `pwr-rate-regime-grid-filter`) and the demand analysis in `docs/tickers/PWR.md`.

**Read.** Read bibliographic metadata, theoretical model, and core propositions via web search summaries on 2026-12-24. We did not inspect the full PDF or mathematical proofs verbatim.

## Summary

- **Claim:** When regulators set a utility's allowed return above its cost of capital, the utility expands physical capital beyond the cost-minimizing ratio.
- **Method:** The authors build a static constrained-optimization model of a regulated monopoly. The firm chooses capital and labor inputs under a fair-rate-of-return cap on its rate base.
- **Findings, as the source reports them:**

| Proposition | Mechanism | Predicted outcome |
| --- | --- | --- |
| Capital-labor bias | Allowed return exceeds cost of capital | Over-investment in physical rate base |
| Cost-of-capital spread | Rising borrowing rates narrow the regulatory spread | Slower utility capital additions |
| Cross-subsidy incentive | Rate-base expansion into adjacent grids | Sustained transmission capital spending |

## Where the claims go beyond the evidence

- **Purely theoretical static model.** The 1962 paper derives first-order conditions without empirical equity return tests or regulatory-lag dynamics.
- **Modern regulatory oversight.** State utility commissions now impose prudency reviews, performance-based ratemaking, and bill-affordability caps that blunt unchecked rate-base growth.
- **No direct contractor pricing link.** Utility rate-base growth raises demand for engineering contractors, but labor shortages or fixed-price overruns can still compress contractor margins.

## Use in this repo

- **Explains Quanta Services' structural utility demand.** Regulated electric utilities (`NEE`, `DUK`, `SO`) grow earnings by expanding transmission and substation rate base, funding multi-decade capital budgets for `PWR`.
- **Motivates utility-contractor rotation and rate filters.** Strategies `pwr-utility-capex-rotation` and `pwr-rate-regime-grid-filter` test whether relative momentum between `PWR` and major utilities or interest-rate regimes improves risk-adjusted returns.
- **Pairs with capital-investment literature.** This review complements [Capital Investments and Stock Returns](capital-investments-stock-returns.md).
