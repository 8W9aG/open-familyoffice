# Why Study Large Projects? An Introduction to Research on Project Finance

**Citation.** Benjamin C. Esty (Harvard Business School). "Why study large projects? An introduction to research on project finance". *European Financial Management* 10(2), June 2004, pp. 213–224. [doi.org/10.1111/j.1354-7798.2004.00247.x](https://doi.org/10.1111/j.1354-7798.2004.00247.x).

**Status.** **Used.** Motivates the project-finance leverage and balance-sheet analysis of `LNG` in `docs/tickers/LNG.md`, plus `lng-credit-spread-regime` and `lng-gross-profitability-cycle`.

**Read.** Read on 2026-12-24 from the published abstract and bibliographic summary. The publisher gates the full journal PDF, so cross-country project-debt tables were not inspected verbatim.

## Summary

**Claim.** Project finance enables capital-intensive infrastructure ventures to sustain far higher debt ratios than corporate balance sheets by isolating cash flows and allocating risks through contracts.

**Method.**

- **Market survey.** Reviews global project-financed capital expenditure across energy, power, pipelines, and industrial plants through the 1990s and early 2000s.
- **Structural comparison.** Contrasts non-recourse special purpose vehicles against conventional corporate debt across leverage, ownership concentration, and governance covenants.
- **Agency framework.** Maps construction, operating, offtake, and sovereign risks to the contracting parties best able to control them.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Typical project debt ratio | Roughly 70% of capital | Far above standard corporate leverage |
| Market growth in the 1990s | Nearly 20% per year | Exceeded \$200B globally by 2001 |
| Agency control mechanism | Cash-flow waterfalls and debt service | Restricts managerial free-cash-flow waste |
| Risk-sharing structure | Turnkey EPC plus long-term offtake | Transfers completion and volume risk away from lenders |

## Where the claims go beyond the evidence

- **Refinancing and rate cycles:** High project leverage amplifies equity sensitivity when credit markets freeze or benchmark yields jump during construction phases.
- **Sponsor equity volatility:** Non-recourse project debt protects the parent from legal default, yet equity holders still absorb first-loss shocks if construction slips.
- **Post-completion deleveraging:** Once trains reach commercial operation, cash-flow risk drops sharply and equity volatility compresses compared with the buildout era.

## Use in this repo

- **LNG capital-structure evolution:** Explains `LNG`'s extreme early-era leverage during Sabine Pass and Corpus Christi construction and its subsequent investment-grade cash-flow transition in `docs/tickers/LNG.md`.
- **Testable strategies:** Motivates testing credit-spread regime filters (`lng-credit-spread-regime`), interest-rate filters (`lng-rate-regime-filter`), and profitability-cycle rules (`lng-gross-profitability-cycle`).
