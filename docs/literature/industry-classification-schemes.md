# What's My Line? A Comparison of Industry Classification Schemes for Capital Market Research

**Citation.** Sanjeev Bhojraj (Cornell University), Charles M. C. Lee (Cornell University), and Derek K. Oler (Cornell University). "What's My Line? A Comparison of Industry Classification Schemes for Capital Market Research." *Journal of Accounting Research*, 41(5), 745–774, December 2003. DOI: `10.1046/j.1475-679X.2003.00122.x`.

**Status.** **used** — motivates `docs/tickers/IYW.md` and explains why `IYW` (ICB classification) and `VGT` (GICS classification) diverge in constituent membership and return comovement.

**Read.** Read via web search summaries and bibliographic records on 2026-12-27. We did not read the full journal PDF or inspect its tables verbatim, so this page reports only directional findings and verified metadata.

## Summary

- **Claim.** Market-oriented industry classifications explain stock return comovement and valuation multiples much better than production-based codes. GICS outperforms SIC, NAICS, and Fama-French groupings across capital-market tests, especially among large-cap US stocks.
- **Method.** The authors compare four industry schemes on US equities from 1994 through 2001: SIC, NAICS, Fama-French 48 industries, and GICS. They test how well each scheme explains stock return comovement and valuation multiples (price-to-book, enterprise value to sales, and price-to-earnings). They also test growth forecasts, R&D intensity, and financial ratios.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Sample period | 1994–2001 US equities (Standard & Poor's database) |
| Schemes tested | GICS, SIC, NAICS, and Fama-French industry groups |
| Return comovement ($R^2$) | GICS achieves significantly higher explanatory power than SIC, NAICS, and Fama-French |
| Valuation multiples & ratios | GICS produces tighter peer groups across multiples, growth rates, and R&D intensity |
| Size split | GICS advantage is largest among large-cap stocks |

## Where the claims go beyond the evidence

- **No ICB test in the original paper.** FTSE and Dow Jones launched ICB after the 1994–2001 sample, so the paper does not test GICS directly against ICB.
- **Short eight-year sample.** The 1994–2001 window coincides with the dot-com boom and bust, when technology definitions shifted rapidly.
- **Static classification boundaries age.** Modern platform conglomerates span software, advertising, and hardware. Reclassifications such as the 2018 GICS Communication Services overhaul moved Alphabet and Meta out of GICS Technology while ICB kept them inside Technology.

## Use in this repo

- **Explains `IYW` versus `VGT` divergence.** `IYW` tracks the Russell 1000 Technology RIC 22.5/45 Capped Index under ICB, which holds Meta and Alphabet alongside Apple, Microsoft, and Nvidia. `VGT` tracks an MSCI GICS Information Technology index that excludes Meta and Alphabet.
- **Motivates peer-spread strategies.** Taxonomy rules create persistent composition gaps between `IYW` and GICS or Nasdaq peers (`VGT`, `QQQ`, `SMH`). Relative-strength switches between `IYW` and sibling ETFs test whether classification drift produces tradable rotation.
- **No protocol change needed.** The result informs ticker selection and strategy design without changing `docs/PROTOCOL.md`.
