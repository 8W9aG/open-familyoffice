# Operating Leverage

**Citation.** Robert Novy-Marx (University of Rochester and NBER). "Operating Leverage". *Review of Finance* 15(1), January 2011, pp. 103–134. [doi.org/10.1093/rof/rfq019](https://doi.org/10.1093/rof/rfq019).

**Status.** **Used.** Motivates `stx-gross-profitability-cycle`, `stx-operating-leverage-cashflow`, and the margin-leverage analysis in `docs/tickers/STX.md`.

**Read.** Read on 2026-12-23 from the published Oxford Academic abstract, RePEc bibliographic record, and secondary empirical summaries. The publisher gates the final journal PDF, so sub-period tables were not inspected verbatim.

## Summary

**Claim.** Operating leverage strongly predicts cross-sectional stock returns within industries and explains why the value premium is strong within industries but weak across industries.

**Method.**

- **Sample.** U.S. domestic common stocks from CRSP and Compustat, sorted within and across industries.
- **Signals.** Operating leverage measured as annual cost of goods sold plus selling, general, and administrative expenses divided by total assets.
- **Evaluation.** Portfolio sorts and Fama-MacBeth regressions comparing intra-industry and cross-industry spreads in operating leverage and book-to-market ratios.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Within-industry operating leverage spread | Positive and significant | Unverified exact monthly alpha from gated PDF |
| Value premium within industries | Strong and monotonic | Driven largely by intra-industry operating leverage |
| Value premium across industries | Weak and non-monotonic | Cross-industry differences reflect capital intensity |

## Where the claims go beyond the evidence

- **Fixed vs. variable costs:** Summing cost of goods sold and SG&A mixes variable material costs with fixed factory depreciation and engineering overhead.
- **Negative book equity:** Heavy share-buyback firms like `STX` often report negative book equity, which breaks standard book-to-market comparisons even within one industry.
- **Cycle timing risk:** High operating leverage amplifies upside during demand booms and magnifies losses during factory underutilization downturns.

## Use in this repo

- **Hardware manufacturing lens:** `STX` runs capital-intensive media and head fabs whose fixed costs create sharp gross-margin and cash-flow swings across nearline demand cycles.
- **Testable strategies:** We test gross-profitability expansion in `stx-gross-profitability-cycle` and operating cash-flow margin expansion in `stx-operating-leverage-cashflow`.
