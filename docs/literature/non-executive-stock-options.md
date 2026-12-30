# Stock Option Plans for Non-Executive Employees

**Citation.** John E. Core and Wayne R. Guay (The Wharton School, University of Pennsylvania). "Stock Option Plans for Non-Executive Employees." *Journal of Financial Economics*, Vol. 61, No. 2 (August 2001), pp. 253–287. DOI: <https://doi.org/10.1016/S0304-405X(01)00062-9>. Empirical study using Compustat, CRSP, ExecuComp, and SEC proxy disclosures.

**Status.** **used** — `docs/tickers/PLTR.md` uses its financing-constraint and reference-point exercise findings to interpret Palantir's broad-based stock-based compensation and insider selling.

**Read.** Read on 2026-12-30 from the published abstract, Wharton bibliographic record, and secondary summaries of the empirical findings. I did not read the full PDF tables verbatim, so this review omits unverified regression coefficients.

**Summary.**

- **Claim**: Firms grant stock options to non-executive employees to attract and retain specialized talent, align incentives, and conserve cash when facing financing constraints. Employee option exercises cluster near 52-week price highs.
- **Method**: Cross-sectional and panel regressions of non-executive option holdings, annual grants, and exercises across 756 U.S. firms from 1994 to 1997. The authors separate non-executive plans from top-five executive grants using footnote disclosures and ExecuComp.
- **Findings, as the source reports them**:

| Sample / test | Setting | Reported finding |
| --- | --- | --- |
| Sample size | 756 U.S. firms, 1994–1997 | Broad-based plans represent a major share of total corporate option overhang |
| Financing constraints | Cross-sectional grant regressions | Cash-constrained, high-growth firms grant more options as a substitute for cash wages |
| Human-capital intensity | Cross-sectional holdings and grants | Firms with high growth opportunities and specialized staff rely more heavily on employee options |
| Exercise timing | Panel exercise regressions controlling for returns | Employee exercises rise sharply near 52-week stock highs and fall near 52-week lows |

**Where the claims go beyond the evidence.**

- **Pre-expensing accounting regime.** The 1994–1997 sample predates SFAS 123R (2004). That rule forced U.S. firms to expense stock options and shifted technology firms toward restricted stock units (RSUs).
- **Short four-year bull window.** All four sample years fell during the 1990s equity expansion. The exercise regressions do not test prolonged bear markets where options remain deep out of the money.
- **Aggregate firm-level exercise data.** Footnote disclosures aggregate exercises across all non-executive employees, masking heterogeneity across tenure, seniority, and diversification needs.

**Use in this repo.**

- **Interpreting Palantir's SBC cycle.** `docs/tickers/PLTR.md` uses Core and Guay's framework to analyze Palantir's heavy early stock-based compensation after its 2020 listing. Operating leverage then drove GAAP profitability as revenue scaled.
- **Insider and employee supply near highs.** Core and Guay's 52-week high exercise clustering contextualizes routine 10b5-1 selling in `sec-insiders` during Palantir's rallies. Scheduled sales do not form an automatic short signal.
- **Related repo literature.** Pairs with [Extreme Governance: An Analysis of Dual-Class Firms in the United States](extreme-governance-dual-class.md) and [Founder-CEOs, Investment Decisions, and Stock Market Performance](founder-ceos-investment-performance.md). Both examine governance in founder-led technology firms.
