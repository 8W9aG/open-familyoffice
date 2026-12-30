# Extreme Governance: An Analysis of Dual-Class Firms in the United States

**Citation.** Paul A. Gompers (Harvard Business School), Joy L. Ishii (Stanford GSB), and Andrew Metrick (Yale SOM), "Extreme Governance: An Analysis of Dual-Class Firms in the United States," *The Review of Financial Studies*, vol. 23, no. 3, March 2010, pp. 1051–1088 (<https://doi.org/10.1093/rfs/hhp024>). Earlier version: NBER Working Paper 10240. No private funding disclosure affects the empirical design.

**Status.** **used** — motivates the governance analysis of dual-class founder-controlled equities in `docs/tickers/META.md` and explains why large capex surges under entrenched voting control carry distinct drawdown risk.

**Read.** Read on 2026-12-30 from the published abstract, NBER working-paper summaries, and secondary bibliographic records. The full journal text, appendix tables, and regression specifications did not come back verbatim. Only sample counts and directional findings from the abstract and verified summaries appear in the table below.

## Summary

**Claim.** In U.S. dual-class corporations, firm value increases with insiders' cash-flow ownership and decreases with insiders' voting control. Separating voting power from economic ownership entrenches management and reduces valuation.

**Method.** The authors build a panel of U.S. single-class and dual-class public firms from 1995 through 2002. They measure firm valuation with Tobin's Q and regress it on insider cash-flow rights, insider voting rights, and the wedge between the two. To address endogeneity in the choice of dual-class structure, they use instrumental variables based on exogenous predictors of dual-class status at the initial public offering.

**Findings, as the source reports them.**

| Finding | Setting | Value |
| --- | --- | --- |
| Sample period | U.S. public equities | 1995–2002 |
| Single-class firms per year | Annual cross-section | 6,345 (2002) to 7,619 (1997) |
| Dual-class share of U.S. firms | 1995–2002 panel | ~6% (~700 to 736 unique firms) |
| Cash-flow rights effect on Tobin's Q | OLS and IV regressions | Positive (incentive alignment) |
| Voting rights effect on Tobin's Q | OLS and IV regressions | Negative (entrenchment discount) |
| Wedge effect on corporate policies | Sales growth, capex, R&D | Quadratic relation with ownership wedge |

## Where the claims go beyond the evidence

- **Pre-tech-boom sample.** The 1995–2002 sample predates the modern wave of mega-cap technology dual-class IPOs such as Alphabet (2004) and Meta Platforms (2012). Earlier dual-class firms were heavily concentrated in media, publishing, and family-run industrials.
- **Valuation levels rather than trading returns.** The core regressions explain cross-sectional Tobin's Q, not out-of-sample risk-adjusted equity returns. A persistent valuation discount does not guarantee negative future returns if the market already prices the wedge.
- **Instrument validity.** Predictors of dual-class status at IPO, such as a founder's name or media industry, can correlate with growth and intangibles. That correlation weakens the exclusion restriction.
- **Non-linear trade-off.** The authors note that high insider cash-flow ownership partially offsets the entrenchment discount. Net effects depend on where a specific firm sits on the cash-flow versus voting-rights curve.

## Use in this repo

- **Governance baseline for `META`.** `docs/tickers/META.md` uses this framework to analyze Meta Platforms' dual-class structure. Mark Zuckerberg holds roughly 60% of voting power alongside a smaller economic stake, and shareholders approved non-voting Class C stock in October 2026.
- **Link to capital discipline.** Entrenchment amplifies the overinvestment channel in [Capital Investments and Stock Returns](capital-investments-stock-returns.md). Without a takeover market, capital expenditure surges such as Meta's 2022 metaverse buildout and 2025–2026 AI expansion require explicit trend and regime filters.
- **Not a standalone cross-sectional signal.** Our store lacks a point-in-time historical dual-class voting-wedge dataset across the S&P 100. Therefore, this paper informs single-name risk management rather than a factor screen.
