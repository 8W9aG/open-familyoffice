# Diversification's Effect on Firm Value

**Citation.** Philip G. Berger (University of Pennsylvania) and Eli Ofek (New York University). "Diversification's effect on firm value". *Journal of Financial Economics* 37(1), January 1995, pp. 39–65. [doi.org/10.1016/0304-405X(94)00798-6](https://doi.org/10.1016/0304-405X(94)00798-6).

**Status.** **Used.** Motivates `wdc-stx-duopoly-spread`, `wdc-sndk-spinoff-spread`, and the conglomerate-discount analysis of `WDC` before its SanDisk spin-off in `docs/tickers/WDC.md`.

**Read.** Read on 2026-12-23 from the published abstract and bibliographic summary. The publisher gates the full journal PDF, so sub-sample regression tables were not inspected verbatim.

## Summary

**Claim.** Multi-segment conglomerates trade at an average 13% to 15% value discount relative to the sum of imputed stand-alone segment values.

**Method.**

- **Sample.** U.S. Compustat firms with segment-level sales, assets, and operating income from 1986 through 1991.
- **Valuation benchmark.** Computes imputed stand-alone values for each segment using median single-segment industry multiples of sales, assets, and EBIT.
- **Mechanism tests.** Regresses excess value on overinvestment in low-Tobin's-q segments, cross-subsidization of loss-making divisions, and segment relatedness.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Average diversification discount | 13% to 15% | Across asset, sales, and EBIT multipliers |
| Related diversification | Smaller value loss | Unrelated segments drive the largest discount |
| Value-loss drivers | Overinvestment and cross-subsidies | Capital flows from strong units to weak units |
| Tax offset | Small positive tax shield | Insufficient to offset operational value loss |

## Where the claims go beyond the evidence

- **Endogenous selection:** Later studies note that firms trading at a discount often choose to diversify. The cross-sectional gap mixes selection with causal destruction.
- **Accounting segment boundaries:** Compustat segment codes can lump economically distinct capital cycles together or split complementary product lines.
- **Post-breakup timing:** Knowing a conglomerate trades at a discount does not specify when an activist or board will unlock that value.

## Use in this repo

- **WDC pre-spin valuation framework:** Explains why `WDC` suffered a structural discount while combining capital-intensive NAND flash fabs with nearline HDDs from 2016 to 2025 in `docs/tickers/WDC.md`.
- **Testable strategies:** Motivates relative-strength tests comparing pure-play `WDC` against `STX` (`wdc-stx-duopoly-spread`) and spun-off `SNDK` (`wdc-sndk-spinoff-spread`).
