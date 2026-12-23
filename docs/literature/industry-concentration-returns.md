# Industry Concentration and Average Stock Returns

**Citation.** Kewei Hou (Ohio State University) and David T. Robinson (Duke University). "Industry Concentration and Average Stock Returns". *Journal of Finance* 61(4), August 2006, pp. 1927–1956. [doi.org/10.1111/j.1540-6261.2006.00893.x](https://doi.org/10.1111/j.1540-6261.2006.00893.x).

**Status.** **Used.** Motivates `stx-wdc-duopoly-spread`, `stx-wdc-cointegration-reversion`, and the HDD duopoly analysis in `docs/tickers/STX.md`.

**Read.** Read on 2026-12-23 from the published abstract, RePEc bibliographic record, and secondary empirical summaries. The publisher gates the final journal PDF, so sub-period tables were not inspected verbatim.

## Summary

**Claim.** Firms in highly concentrated industries earn lower average stock returns than firms in competitive industries, even after controlling for size, book-to-market, and momentum.

**Method.**

- **Sample.** U.S. common stocks on NYSE, AMEX, and Nasdaq from July 1963 to December 2001 using CRSP and Compustat.
- **Signals.** Industry concentration measured by the sales-based Herfindahl-Hirschman Index across three-digit SIC industries, sorted into quintiles each year.
- **Evaluation.** Cross-sectional Fama-MacBeth regressions and quintile portfolio returns controlling for size, book-to-market, momentum, leverage, and market beta.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Concentrated vs. competitive industries | Lower average returns in concentrated industries | Unverified exact monthly spread from gated PDF |
| Factor controls | Survives size, value, and momentum controls | Holds after leverage and market beta |
| Mechanism | Barriers to entry reduce distress risk | Concentration also shifts innovation risk |

## Where the claims go beyond the evidence

- **Compustat-only market share:** Computing Herfindahl indices from public U.S. firms omits private competitors and foreign rivals, such as Toshiba in hard disk drives.
- **Technological regime shifts:** A mature duopoly still faces sharp return swings. New technology cycles, such as HAMR or AI nearline demand, reset pricing power.
- **Static industry codes:** Fixed SIC codes miss cross-industry substitution, such as solid-state drives competing against hard disk drives for enterprise workloads.

## Use in this repo

- **HDD duopoly lens:** `STX` and `WDC` operate as an effective nearline hard-disk duopoly, which makes their relative spread and shared industry cycle central to `docs/tickers/STX.md`.
- **Testable strategies:** We test duopoly relative-strength rotation in `stx-wdc-duopoly-spread` and short-term duopoly mean reversion in `stx-wdc-cointegration-reversion`.
