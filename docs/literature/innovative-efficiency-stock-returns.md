# Innovative Efficiency and Stock Returns

**Citation.** David Hirshleifer (UC Irvine), Po-Hsuan Hsu (University of Hong Kong), and Dongmei Li (UC San Diego), *"Innovative Efficiency and Stock Returns."* *Journal of Financial Economics*, Vol. 107, No. 3 (March 2013), pp. 632–654. DOI: `10.1016/j.jfineco.2012.09.011`.

**Status.** **used**: motivates the patent-to-R&D efficiency discussion in `docs/tickers/QCOM.md` and the semiconductor peer-rotation strategies built around `QCOM`.

**Read.** Read on 2026-12-29 via the ScienceDirect abstract, RePEc record and academic summaries of Hirshleifer, Hsu and Li (2013). Full regression tables and online appendices were not inspected verbatim.

## Summary

- **Claim:** Firms that generate more patents or citations per dollar of R&D capital earn higher future stock returns than less efficient R&D spenders.
- **Method:** Annual portfolio sorts and Fama-MacBeth regressions across US equities from 1982 to 2008. The authors match USPTO patent records to CRSP and Compustat. They define innovative efficiency as patents or citations scaled by R&D capital and test an Efficient Minus Inefficient (EMI) factor against Carhart four-factor benchmarks.
- **Findings, as the source reports them:**

| Portfolio / Test | Setting | Reported result |
| --- | --- | --- |
| High minus low innovative efficiency | US equities, 1982–2008 | Positive, statistically significant Carhart four-factor alpha |
| EMI factor Sharpe ratio | Tangency portfolio test | High Sharpe ratio with large incremental tangency weight |
| Subsample splits | Low attention, high uncertainty | Stronger return predictability where investor attention is lower |

## Where the claims go beyond the evidence

- **Cross-sectional breadth:** The EMI spread spans small and mid-cap patenting firms where liquidity and shorting costs are much higher than in mega-cap semiconductors.
- **Standard-essential patent differences:** Raw patent counts per R&D dollar do not separate royalty-bearing standard-essential portfolios like `QCOM`'s QTL division from defensive patent stockpiles.
- **Sample period:** The baseline sample ends in 2008, before mobile SoC consolidation and AI accelerator spending reshaped semiconductor R&D intensity.

## Use in this repo

- **Relevant to QCOM's dual model:** Qualcomm pairs high-R&D fabless chip design (QCT) with high-margin patent licensing (QTL), making innovative efficiency central to its valuation.
- **Testable implication:** Without a live USPTO patent feed, cross-sectional momentum and volatility-managed rotation across semiconductor peers (`QCOM`, `AVGO`, `NVDA`, `AMD`, `TXN`, `INTC`, `MU`, `AMAT`, `LRCX`) tests whether prices reflect persistent innovation leaders.
- **Data gap:** `sec-xbrl` carries GAAP R&D expense for registered issuers, while our store lacks point-in-time USPTO patent grant and citation counts.
