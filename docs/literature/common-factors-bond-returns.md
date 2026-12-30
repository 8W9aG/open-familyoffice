# Common Factors Affecting Bond Returns

## Citation

Robert Litterman (Goldman, Sachs & Co.) and Jose Scheinkman (University of Chicago). "Common Factors Affecting Bond Returns." *The Journal of Fixed Income*, Vol. 1, No. 1, pp. 54-61, Summer 1991. DOI: <https://doi.org/10.3905/jfi.1991.692347>. No public replication code accompanies the original article.

## Status

**used** — Shows that level, steepness, and curvature explain nearly all U.S. Treasury return variance. Motivates `docs/tickers/VGIT.md` and duration-switching strategies across the Treasury curve.

## Read

Read on 2026-12-29 from published bibliographic records and academic summaries of the *Journal of Fixed Income* article. We did not read the full PDF tables verbatim.

## Summary

- **Claim:** Three empirical yield-curve factors — level, steepness, and curvature — explain over 95% of the variance of U.S. Treasury bond returns across maturities.
- **Method:** Principal component analysis (PCA) on weekly U.S. Treasury zero-coupon and coupon bond returns from February 22, 1984 through August 17, 1988. The authors compare single-factor duration hedging against three-factor hedges.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Three-factor variance share across liquid Treasuries (1984-1988) | Explains at least 94% of return variance per maturity, and roughly 97% to 98% on average |
| Factor 1 (Level / shift) | Dominant parallel shift factor affecting all maturities in the same direction |
| Factor 2 (Steepness / twist) | Non-parallel factor moving short and long yields in opposite directions |
| Factor 3 (Curvature / butterfly) | Hump factor moving intermediate maturities relative to short and long wings |
| Multi-factor versus duration hedging | Three-factor hedging cuts residual portfolio variance sharply compared with duration matching alone |

## Where the claims go beyond the evidence

- **Short four-year sample.** The 1984 to 1988 dataset covers one post-Volcker disinflationary window and excludes zero-lower-bound and modern quantitative easing regimes.
- **Static factor loadings.** PCA estimates assume stable covariance structure across maturities, whereas factor weights shift during monetary policy regime changes.
- **Gross returns without trading friction.** The hedging comparisons ignore bid-ask spreads, repo financing costs, and ETF tracking drag.

## Use in this repo

- **Explains `VGIT`'s place in the curve belly.** `VGIT` holds 3- to 10-year Treasuries (`docs/tickers/VGIT.md`), giving direct exposure to level and curvature while avoiding the extreme duration of 20-year bonds (`TLT`).
- **Complements curve-slope and term-premium reviews.** Pairs with [Pricing the Term Structure with Linear Regressions](pricing-term-structure-linear-regressions.md) and [Bond Risk Premia](bond-risk-premia.md).
- **Motivates maturity-rotation sleeves.** Supports testing curve-steepness gates (`T10Y2Y`) and relative-momentum switches between `VGIT`, `VGSH`, and `TLT` in the `vgit-*` strategy suite.
