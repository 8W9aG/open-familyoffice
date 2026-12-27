# Asset Growth and the Cross-Section of Stock Returns

**Citation.** Michael J. Cooper (University of Utah), Huseyin Gulen (Purdue University), and Michael J. Schill (University of Virginia). "Asset Growth and the Cross-Section of Stock Returns". *The Journal of Finance* 63(4), August 2008, pp. 1609–1651. [doi.org/10.1111/j.1540-6261.2008.01370.x](https://doi.org/10.1111/j.1540-6261.2008.01370.x).

**Status.** **Used.** `asset-growth-sp100` tests total asset growth on the S&P 100, and this review closes #1653. It also frames Microsoft's heavy AI capital spending cycle.

**Read.** Read on 2026-12-27 from the EconPapers abstract and published bibliographic summaries. The publisher gates the full journal PDF behind a paywall, so sub-period tables remain unverified.

## Summary

**Claim.** Annual total asset growth strongly predicts future cross-sectional stock returns. Firms that expand total assets fast earn lower future returns than firms that shrink or hold assets steady.

**Method.**

- **Sample.** U.S. non-financial stocks on NYSE, AMEX, and NASDAQ from 1968 to 2003.
- **Measure.** Annual percentage change in total assets (`AT(t) / AT(t-1) - 1`) from fiscal year `t-1` to fiscal year `t`.
- **Portfolio rule.** Sort stocks into deciles each June on prior fiscal-year asset growth and hold from July to the next June.
- **Baselines.** Compare against market capitalization, book-to-market, prior returns, accruals, and Fama-French three-factor regressions.

**Findings, as the source reports them.**

| Setting | Reported spread (Low minus High) | Notes |
| --- | --- | --- |
| Equal-weighted deciles, 1968–2003 | 19.5% a year | Annualized spread between lowest and highest asset-growth deciles |
| Value-weighted deciles, 1968–2003 | 8.4% a year | Persists across size groups, including large-capitalization stocks |

## Where the claims go beyond the evidence

- **Small-cap concentration:** The equal-weighted spread (19.5%) more than doubles the value-weighted spread (8.4%), so smaller firms carry much of the headline effect.
- **Post-2003 mega-cap shift:** The sample ends in 2003, before cloud hyperscalers turned massive capital spending into high-margin recurring infrastructure revenue.
- **Factor overlap:** Later five-factor models absorb asset growth into the conservative-minus-aggressive investment factor (`CMA`).
- **Gated tables:** We did not verify the exact large-cap decile t-statistics from the paywalled PDF.

## Use in this repo

- **Existing S&P 100 test:** `asset-growth-sp100` ranks S&P 100 members on four-filing `filed(assets)` growth and reaches `candidate` status (net Sharpe `+0.64`), though it trails equal-weight 1/N.
- **Relevance to MSFT:** Microsoft spent $39.4 billion in cash on property and equipment in FY2027 Q1 alone. This paper warns that rapid balance-sheet expansion often precedes lower risk-adjusted returns unless new assets earn above the cost of capital.
- **Follow-up:** This review requires no code change. Future tests of `MSFT` against less capital-intensive peers (`AAPL`, `VIG`, `SPY`, `QQQ`) test whether the market penalizes hyperscaler capital intensity.
