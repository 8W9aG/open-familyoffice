# Implied Equity Duration: A New Measure of Equity Risk

**Citation.** Patricia M. Dechow (University of Michigan), Richard G. Sloan (University of Michigan), and Mark T. Soliman (Stanford University). "Implied Equity Duration: A New Measure of Equity Risk." *Review of Accounting Studies*, Vol. 9, Nos. 2–3, June 2004, pp. 197–228. DOI: `https://doi.org/10.1023/B:RAST.0000028186.44328.3f`. The journal page links no public code archive.

**Status.** **used** — Adapts Macaulay bond duration to equities and shows that high-duration growth stocks carry higher beta, higher volatility, and sharper discount-rate sensitivity. It motivates `docs/tickers/VGT.md`, `vgt-rates-duration-switch`, and `vgt-tlt-duration-barbell`.

**Read.** Read on 2026-12-27 through the published journal abstract, RePEc record, and indexed academic summaries. The cash-flow forecasting design and cross-sectional decile patterns come from those sources. Full regression tables and sensitivity appendices were not read verbatim.

## Summary

- **Claim.** Equity cash-flow timing creates measurable duration risk akin to fixed-income duration. Stocks with distant cash flows show higher beta and volatility, yet earn lower average future returns.
- **Method.** The authors project firm-level cash flows from accounting ratios (return on equity, sales growth, and book equity) plus a terminal perpetuity value. They compute implied Macaulay duration for U.S. equities, sort stocks into duration deciles, and test future returns, betas, volatilities, and Fama-French factor loadings.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Total volatility | Cross-sectional decile sort | Rises monotonically with implied equity duration |
| Market beta | Cross-sectional decile sort | Higher-duration growth equities carry higher market beta |
| Future returns | Long-short duration deciles | High-duration equities earn lower average future returns than low-duration equities |
| Factor overlap | Fama-French three-factor tests | Implied equity duration largely subsumes the book-to-market (`HML`) factor |

## Where the claims go beyond the evidence

- **Accounting-forecast assumptions.** Implied duration depends on assumed mean-reversion speeds for return on equity and sales growth, plus a constant cost of equity. Changing those inputs shifts absolute duration numbers.
- **Pre-2004 U.S. sample.** The empirical tests cover U.S. equities before the post-2010 era of mega-cap software and semiconductor profitability. High-margin technology leaders later outperformed low-duration value stocks for over a decade.
- **No sector ETF or Treasury-yield timing rule.** The paper tests cross-sectional stock deciles, not time-series switching between a technology ETF and Treasury bonds (`TLT`) or a 10-year yield signal (`DGS10`).

## Use in this repo

- **Explains `VGT`'s rate sensitivity.** Information technology holds high valuation multiples and distant free-cash-flow horizons relative to value or dividend sectors (`SCHD`, `VHT`). That structure explains why `VGT` sells off sharply when long-end yields (`DGS10`) surge, as in 2022.
- **Motivates rate and duration strategies.** `vgt-rates-duration-switch`, `vgt-tlt-duration-barbell`, and `vgt-schd-growth-vs-dividend-rotation` test whether combining `VGT` with long Treasuries or short-duration dividend equities improves risk-adjusted returns after spreads and UK tax.
