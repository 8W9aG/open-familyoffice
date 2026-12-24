# Corporate Focus and Value Creation: Evidence from Spinoffs

**Citation.** Lane A. Daley (University of Alberta), Vikas Mehrotra (University of Alberta), and Ranjini Sivakumar (University of Waterloo). "Corporate focus and value creation: Evidence from spinoffs". *Journal of Financial Economics* 45(2), August 1997, pp. 257–281. [doi.org/10.1016/S0304-405X(97)00018-4](https://doi.org/10.1016/S0304-405X(97)00018-4).

**Status.** **Used.** Motivates `wdc-sndk-spinoff-spread`, `wdc-stx-duopoly-spread`, and the SanDisk separation analysis in `docs/tickers/WDC.md`.

**Read.** Read on 2026-12-23 from the published abstract and bibliographic summary. The publisher gates the full journal PDF, so event-window t-statistics were not inspected verbatim.

## Summary

**Claim.** Spin-offs create significant shareholder value and operating gains only when parent and subsidiary operate in different industries, increasing corporate focus.

**Method.**

- **Sample.** 85 tax-free U.S. corporate spin-offs completed between 1975 and 1991, split into cross-industry (different two-digit SIC) and own-industry groups.
- **Event study.** Measures announcement-window abnormal stock returns for cross-industry versus own-industry separations.
- **Operating performance.** Tracks industry-adjusted return on assets (ROA) for both the parent and spun-off entity before and after separation.

**Findings, as the source reports them.**

| Group | Reported figure | Notes |
| --- | --- | --- |
| Cross-industry spin-offs | Significant positive excess return | Driven by removing unrelated business drag |
| Own-industry spin-offs | No significant excess return | Separating similar units adds little focus |
| Post-spin ROA | Improves for cross-industry parents | Operating gains concentrate in the remaining parent |

## Where the claims go beyond the evidence

- **Small event sample:** Eighty-five spin-offs over sixteen years leave thin statistical power across sectors and macro regimes.
- **SIC-code rigidity:** Two-digit SIC codes can classify HDD manufacturing and NAND wafer fabrication together even though their capital cycles diverge sharply.
- **Cyclical confounding:** Post-spin parent ROA gains can coincide with industry demand booms, such as AI cloud storage demand after February 2025.

## Use in this repo

- **Parent re-rating lens:** Complements `spinoff-returns` (Cusatis, Miles, and Woolridge 1993) by explaining why the remaining parent (`WDC`) re-rated sharply after spinning off `SNDK` in `docs/tickers/WDC.md`.
- **Testable strategies:** Motivates comparing `WDC` against spun-off `SNDK` (`wdc-sndk-spinoff-spread`) and testing pure-play HDD trend persistence (`wdc-vix-trend-vol-target`).
