# Demographics and Industry Returns

**Citation.** Stefano DellaVigna (University of California, Berkeley) and Joshua M. Pollet (University of Illinois at Urbana-Champaign), *"Demographics and Industry Returns,"* *American Economic Review*, Vol. 97, No. 5 (December 2007), pp. 1667–1702. DOI: `10.1257/aer.97.5.1667`.

**Status.** **used**: motivates the demographic demand driver in `docs/tickers/VHT.md` and the broad healthcare allocation strategies `vht-spy-defensive-market-switch` and `vht-qqq-healthcare-tech-barbell`.

**Read.** Read on 2026-12-26 via the *American Economic Review* abstract and published summary records. Full appendix tables and cohort-forecast regressions were not inspected verbatim.

## Summary

- **Claim:** Predictable cohort-size shifts forecast industry profitability and generate abnormal industry stock returns five to ten years ahead because investors underreact to distant demographic information.
- **Method:** The authors combine US Census cohort projections with Consumer Expenditure Survey age-spending profiles across 20 age-sensitive industries, including healthcare and nursing care. They test whether near-term and five-to-ten-year demographic demand forecasts predict accounting profitability and annual industry stock returns.
- **Findings, as the source reports them:**

| Metric | Setting | Reported result |
| --- | --- | --- |
| Profitability predictability | Age-sensitive US industries | Cohort forecasts predict future industry profitability |
| Short-horizon return link | Near-term demographic growth | No significant return predictability |
| Long-horizon return link | 5-to-10-year demographic demand growth | 1 pp higher growth predicts 5 to 10 pp higher annual abnormal return |
| Zero-cost long-short portfolio | Favorable minus unfavorable demographic industries | Roughly 6% annualized risk-adjusted return |
| Mechanism | Behavioral asset pricing model | Investor inattention to distant cash flows |

## Where the claims go beyond the evidence

- **Small industry cross-section:** Only 20 age-sensitive industries enter the main test, so healthcare sub-sectors share few independent observations.
- **Historical baby-boom dominance:** Much of the post-war cohort variation comes from one US baby-boom wave rather than repeated independent demographic cycles.
- **No trading-cost or tax model:** The 6% zero-cost portfolio abstracts from short-sale borrow costs, turnover, and taxable-account drag.

## Use in this repo

- **Explains secular healthcare drift:** `VHT` holds over 400 US healthcare firms spanning pharmaceuticals, devices, managed care, and providers. Population aging provides a slow, non-cyclical demand tailwind behind `VHT`'s long-run compounding (`docs/tickers/VHT.md`).
- **Limits short-term timing:** Because demographic demand unfolds over 5 to 10 years, it supports buy-and-hold or low-turnover barbell allocations (`vht-qqq-healthcare-tech-barbell`, `vht-gld-healthcare-gold-barbell`) rather than high-frequency timing.
- **Data gap:** Our store holds no Census demographic projection vintages or industry-level age-spending weights.
